"""Offline checks for the packaged catalogue. Run with python work/webtest.py."""
import csv
import io
import json
import re
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, Error

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
PREVIEW = WORK / 'preview'
LOG = WORK / 'webtest.log'
HTML = ROOT / '02_Каталог_проблем_и_решений.html'
lines = []
blocked = []
errors = []


def check(ok, label):
    if not ok:
        raise AssertionError(label)
    lines.append('OK  ' + label)


def launch(p):
    for channel in ('chrome', None, 'msedge'):
        try:
            kw = dict(channel=channel) if channel else {}
            br = p.chromium.launch(headless=True, args=['--disable-background-networking'], **kw)
            lines.append(f'Браузер {channel or "chromium"} {br.version}')
            return br
        except Error as exc:
            last = exc
    raise last


def block(route):
    blocked.append(route.request.url)
    route.abort('blockedbyclient')


def screen(br, url, mobile=False):
    context = br.new_context(
        viewport=dict(width=390, height=844) if mobile else dict(width=1490, height=970),
        device_scale_factor=1, is_mobile=mobile, has_touch=mobile, locale='ru-RU',
        accept_downloads=True, service_workers='block', offline=True,
    )
    context.route(re.compile(r'^https?://', re.I), block)
    page = context.new_page()
    page.set_default_timeout(6000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url, wait_until='load')
    page.locator('.problem h1').wait_for()
    page.evaluate('document.fonts.ready.then(()=>true)')
    return context, page


def number(page):
    return int(re.findall(r'\d+', page.locator('#found').inner_text())[-1])


def download(page, selector, ext):
    with page.expect_download() as ev:
        page.locator(selector).click()
    item = ev.value
    check(item.suggested_filename.lower().endswith(ext) and not item.failure(),
          'Выгрузка ' + item.suggested_filename)
    return Path(item.path()).read_bytes()


def fits(page):
    return page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1')


def smoke(url, br):
    desktop, page = screen(br, url)
    q = page.locator
    data = page.evaluate('JSON.parse(document.getElementById("dataset").textContent)')
    if isinstance(data, dict):
        data = data['rows']
    count = len(data)
    distinct = {r['id'] for r in data}
    check(len(distinct) == count and count >= 208, f'{count} вариантов с уникальными идентификаторами')
    check(len({r['mid'] for r in data}) == 208, '208 исходных проявлений доступны в каталоге')
    check(number(page) == count and fits(page), 'Все варианты открываются без горизонтальной прокрутки окна')
    check(q('.problem p').text_content() == data[0]['problem'], 'Полное исходное описание в первой карточке')
    check(len(q('.part').all()) >= 4 and len(q('details').all()) >= 3, 'Основные разделы и дополнительные сведения')
    check(q('#storage').is_hidden(), 'Локальное сохранение доступно')
    page.screenshot(path=str(PREVIEW/'web.png'), animations='disabled')
    q('#jump [data-step="1"]').click()
    check(q('#index').input_value() == '2' and q('#count').inner_text().startswith('2 '),
          'Переход вперёд и счётчик уникальных просмотров')
    q('#jump [data-step="-1"]').click()
    check(q('#index').input_value() == '1' and q('#count').inner_text().startswith('2 '),
          'Переход назад без повторного подсчёта')
    page.keyboard.press('ArrowRight')
    check(q('#index').input_value() == '2', 'Перелистывание клавиатурой')
    q('#index').fill(str(count))
    q('#index').press('Enter')
    check(q('#index').input_value() == str(count) and q('#jump [data-step="1"]').is_disabled(),
          'Переход к последней карточке')
    q('#clear').click()
    mid = next((r['mid'] for r in data if sum(a['mid'] == r['mid'] for a in data) > 1), None)
    if mid:
        q('#search').fill(mid)
        variants = q('.variant [data-target]')
        check(variants.count() >= 2, 'Для эпизода с альтернативой доступны варианты')
        vid = variants.nth(1).get_attribute('data-target')
        variants.nth(1).click()
        check(vid in q('.rail .key').inner_text(), 'Переключение варианта без потери эпизода')
        q('#clear').click()
    q('#search').fill('НЕТ_СОВПАДЕНИЙ_ХФЦ_5631')
    check(number(page) == 0 and q('#resetEmpty').is_visible(), 'Пустая выдача с возможностью сброса')
    q('#resetEmpty').click()
    q('#search').fill(data[0]['title'][:28])
    check(number(page) > 0 and q('.problem h1').text_content() == data[0]['title'],
          'Текстовый поиск на русском языке')
    q('#clear').click()
    for key in ('country', 'industry', 'type', 'dept', 'tech', 'difficulty', 'status', 'local', 'grade', 'variant'):
        control = q(f'[data-filter="{key}"]')
        values = control.evaluate('(s)=>Array.from(s.options).map(x=>x.value).filter(Boolean)')
        check(bool(values), f'Заполнен фильтр {key}')
        value = values[-1]
        control.select_option(value=value)
        n = sum((value in str(r[key])) if key == 'status' else (str(r[key]) == value) for r in data)
        check(number(page) == n and n > 0, f'Фильтр {key}, совпадений {n}')
        q('#clear').click()
    for mode, n in [('ai', sum(bool(r['ai']) for r in data)),
                    ('classic', sum(not r['ai'] and not r['org'] for r in data))]:
        q(f'[data-mode="{mode}"]').click()
        check(number(page) == n, f'Фильтр {mode}, совпадений {n}')
    q('[data-mode="all"]').click()
    q('[data-view="table"]').click()
    check(q('tbody tr').count() == count and fits(page), 'Все строки в таблице, прокрутка внутри таблицы')
    q('th [data-sort="industry"]').click()
    q('tbody tr').first.locator('input').check()
    q('tbody tr').nth(1).locator('input').check()
    check('2' in q('#picked').inner_text(), 'Отмечены две строки таблицы')
    q('tbody .openrow').first.click()
    check(q('#note').is_visible(), 'Переход из таблицы в карточку')
    q('details summary').first.click()
    check(q('details').first.evaluate('el=>el.open'), 'Раскрытие источников')
    q('.savebox [data-flag="reject"]').click()
    check(q('[data-flag="reject"]').get_attribute('aria-pressed') == 'true', 'Отметка «Не подходит»')
    q('[data-flag="fav"]').click()
    q('[data-flag="later"]').click()
    check(q('[data-flag="reject"]').get_attribute('aria-pressed') == 'false', 'Сброс несовместимой отметки')
    note = 'Нужна сверка с владельцем.\n<проверка> "данных" & отчёта'
    q('#note').fill(note)
    card_id = q('.rail .key').inner_text()
    page.reload(wait_until='load')
    check(q('#note').input_value() == note and q('.rail .key').inner_text() == card_id,
          'Повторное открытие карточки и сохранение многострочного комментария')
    for key in ['fav','later']:
        check(q(f'[data-flag="{key}"]').get_attribute('aria-pressed') == 'true',
              'Сохранена отметка '+key)
    q('[data-filter="marks"]').select_option(value='fav')
    check(number(page) == 1, 'Фильтр избранного')
    q('#tools').click()
    selected = json.loads(download(page, '#exportJSON', '.json'))
    check(len(selected) == 2 and any(r['user'].get('note') == note for r in selected),
          'JSON выбранных решений включает комментарий и отфильтрованную запись')
    raw = download(page, '#exportSelection', '.csv').decode('utf-8-sig')
    parsed = list(csv.reader(io.StringIO(raw), delimiter=';'))
    check(len(parsed) == 3 and all(len(r) == len(parsed[0]) for r in parsed) and
          any(r[-1] == note for r in parsed[1:]), 'CSV корректно сохраняет кавычки и переносы строк')
    backup = download(page, '#backup', '.json')
    check(bool(json.loads(backup)['marks']), 'Резервная копия содержит отметки')
    q('#closeDialog').click()
    q('#clear').click()
    q('[data-filter="marks"]').select_option(value='note')
    q('#note').fill('Временная правка')
    q('#tools').click()
    q('#file').set_input_files({'name':'test.json','mimeType':'application/json','buffer':b'{}'})
    page.wait_for_function("document.getElementById('importInfo').textContent.includes('Выберите копию')")
    check(q('#confirmImport').is_hidden(), 'Чужой JSON не заменяет заметки')
    q('#file').set_input_files({'name':'restore.json','mimeType':'application/json','buffer':backup})
    q('#confirmImport').click()
    check(q('#note').input_value() == note, 'Импорт копии восстановил исходный комментарий')
    desktop.close()
    mobile, phone = screen(br, url, True)
    q = phone.locator
    check(fits(phone) and q('#openFilters').is_visible() and q('#filters').is_hidden(),
          'Карточка на экране 390 × 844')
    phone.screenshot(path=str(PREVIEW/'mob.png'), animations='disabled')
    q('#openFilters').click()
    q('[data-filter="country"]').select_option(index=1)
    q('#closeFilters').click()
    check(0 < number(phone) < count and fits(phone), 'Мобильный фильтр по стране')
    q('#jump [data-step="1"]').click()
    check(q('#index').input_value() == '2', 'Мобильное перелистывание')
    q('[data-view="table"]').click()
    check(q('.tablepane').is_visible() and fits(phone), 'Таблица не раздвигает мобильное окно')
    mobile.close()
    check(not errors, 'Нет ошибок JavaScript ' + ' '.join(errors[:2]))
    check(not blocked, f'Внешних запросов при открытии и работе интерфейса {len(blocked)}')


if __name__ == '__main__':
    start = time.monotonic()
    PREVIEW.mkdir(exist_ok=True, parents=True)
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HTML
    if not target.is_file():
        raise FileNotFoundError(target)
    with sync_playwright() as p:
        browser = launch(p)
        try:
            smoke(target.as_uri(),browser)
        except Exception:
            print('\n'.join(lines[-5:]), file=sys.stderr)
            print('JS', errors[:3], 'HTTP', blocked[:3], file=sys.stderr)
            raise
        finally:
            browser.close()
    lines.append(f'Успешно. Проверка заняла {time.monotonic()-start:.1f} с.')
    LOG.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(lines[-1])
