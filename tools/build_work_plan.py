"""Build the offline project reader from the repository's Markdown and CSV files."""
from pathlib import Path
import csv
import html
import os
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
CUSTOM = WORK / 'Индивидуальные_проекты'
SOURCE = ROOT / 'IMPLEMENTATION_PLAN.md'
PRODUCTS = WORK / 'Продукты_95.md'
DEST = WORK / 'План_работ.html'
PAGES = {SOURCE: 'plan', CUSTOM / 'README.md': 'custom',
         CUSTOM / 'Агентства.md': 'research', WORK / 'Открытые_вопросы.md': 'open',
         WORK / 'Реестр_работы_166.csv': 'services', PRODUCTS: 'products'}
esc = html.escape


def read(path):
    return path.read_text(encoding='utf-8-sig')


def link(path, ref, caption):
    if ref.startswith(('https://', 'http://')):
        href = ref
    else:
        target, _, anchor = ref.partition('#')
        p = (path.parent / target).resolve()
        if not p.is_relative_to(ROOT) or not p.exists():
            raise ValueError(f'Bad link in {path.name} to {ref}')
        href = ('#' + PAGES[p] if p in PAGES else
                Path(os.path.relpath(p, WORK)).as_posix() + (('#' + anchor) if anchor else ''))
    attr = '' if href.startswith('#') else ' target="_blank" rel="noopener noreferrer"'
    return f'<a href="{esc(href)}"{attr}>{esc(caption)}</a>'


def inline(path, value):
    tokens = re.compile(r'\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|\x60([^\x60]+)\x60')
    last = 0
    out = []
    for token in tokens.finditer(value):
        out.append(esc(value[last:token.start()]))
        title, url, bold, code = token.groups()
        if url:
            out.append(link(path, url, title))
        elif bold:
            out.append('<b>' + esc(bold) + '</b>')
        else:
            out.append('<code>' + esc(code) + '</code>')
        last = token.end()
    out.append(esc(value[last:]))
    return ''.join(out)


def md(path, source):
    chunks = []
    for part in re.split(r'\n\s*\n', source.strip()):
        lines = part.splitlines()
        fmt = lambda x: inline(path, x)
        if part.startswith('|'):
            grid = []
            for n, line in enumerate(lines):
                if n == 1:
                    continue
                tag = 'th' if n == 0 else 'td'
                cells = [f'<{tag}>{fmt(v.strip())}</{tag}>' for v in line.strip('|').split('|')]
                grid.append('<tr>' + ''.join(cells) + '</tr>')
            chunks.append('<div class="scroll"><table>' + ''.join(grid) + '</table></div>')
        elif part.startswith('>'):
            chunks.append('<blockquote>' + ''.join('<p>'+fmt(l.lstrip('> '))+'</p>' for l in lines if l.strip('> ')) + '</blockquote>')
        elif part.startswith('- ') or re.match(r'\d+\. ', part):
            tag = 'ul' if part.startswith('- ') else 'ol'
            items = [re.sub(r'^(?:\d+\.|-) ', '', x) for x in lines]
            chunks.append('<'+tag+'>'+''.join('<li>'+fmt(t)+'</li>'for t in items)+'</'+tag+'>')
        elif part.startswith('#'):
            level = min(3, len(part) - len(part.lstrip('#')))
            chunks.append(f'<h{level}>'+fmt(part.lstrip('# '))+f'</h{level}>')
        else:
            chunks.append('<p>'+fmt(part)+'</p>')
    return '\n'.join(chunks)


def plan():
    head, *steps = re.split(r'^## ', read(SOURCE), flags=re.M)
    intro, _, footer = head.strip().partition('\n\n[Открыть продукты')
    out = [md(SOURCE, intro), '<div class="shortcut"><a href="#products">Открыть 95 продуктов →</a><a href="#services">Проверить задачу →</a><a href="#custom">Если задача своя →</a></div>']
    if len(steps) != 9:
        raise ValueError('Check the number of stages in the plan')
    for num, block in enumerate(steps, 1):
        heading, body = block.split('\n', 1)
        if num == 9:
            out.append(md(SOURCE, '## '+block))
            continue
        heading = re.sub(r'^\d+\. ', '', heading)
        active = ' open' if num == 1 else ''
        badge = '<small>Сейчас</small>' if num == 1 else ''
        out.append(f'<details class="stage"{active}><summary><span class="no">{num:02d}</span><b>{esc(heading)}</b>{badge}</summary><div>{md(SOURCE,body)}</div></details>')
    if footer:
        out.append('<p class="note">'+inline(SOURCE,'[Открыть продукты'+footer)+'</p>')
    return ''.join(out)


def agency_report():
    path = CUSTOM / 'Агентства.md'
    intro, *groups = re.split(r'^## ', read(path), flags=re.M)
    content = [md(path, intro)]
    seen = 0
    for group in groups:
        title, *agencies = re.split(r'^### ', group, flags=re.M)
        if not agencies:
            content.append(md(path, '## '+title))
            continue
        content.append('<h2>'+esc(title.strip())+'</h2>')
        for report in agencies:
            name, body = report.split('\n', 1)
            seen += 1
            content.append('<details class="agency"><summary><b>'+esc(name.strip())+'</b></summary><div>'+md(path,body)+'</div></details>')
    if seen != 30:
        raise ValueError('Unexpected agency count')
    return ''.join(content)


def csv_rows(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter=';'))


def products():
    original = ROOT / 'sources/antigravity/01_ОТОБРАННЫЕ_УСЛУГИ_СТРУКТУРА_ПОЛНЫЙ_ЧИСТОВОЙ_КАТАЛОГ.md'
    raw = read(original).split('# ЧАСТЬ Б.')[0].splitlines()
    source = {}
    for line_no, line in enumerate(raw, 1):
        header = re.match(r'^## (\d+)\. ', line)
        if header:
            section = int(header[1])
        item = re.match(r'^(\d+)\. ', line)
        if item:
            key = f'А{section:02}.{int(item[1]):02}'
            if key in source:
                raise ValueError(f'Duplicate product {key}')
            source[key] = (line_no, line.strip())
    refs = {r['Часть А']: r for r in csv_rows(ROOT/'STRUCTURA_Проверка/05_Сопоставление_95.csv')}
    tasks = {r['Код']: r for r in csv_rows(WORK/'Реестр_работы_166.csv')}
    suppliers = csv_rows(ROOT/'STRUCTURA_Решение/08_Источники_РФ_из_проверки.csv')
    candidates = csv_rows(ROOT/'STRUCTURA_Решение/06_Альтернативы_перепроверка.csv')
    catalog = read(PRODUCTS)
    chapter = re.findall(r'^## (А\d\d)\n\n\*\*(.+?)\*\*$', catalog, re.M)
    rows = re.findall(r'^### (А\d\d\.\d\d) · (.+)\n\n(.+)\n\n\*\*Как проверить весь продукт\.\*\* (.+)\n\n(.+)$', catalog, re.M)
    if (len(source) != 95 or list(source) != [r[0] for r in rows] or set(source) != set(refs)
            or [c[0] for c in chapter] != [f'А{k:02}' for k in range(1, 13)]):
        raise ValueError('Check the original catalog, the 95 product entries and the 12 sections')
    counts = Counter(k[:3] for k in source)
    options = ''.join(f'<option value="{code}">{code} · {esc(name)} ({counts[code]})</option>' for code, name in chapter)
    parts = ['''<h1>95 продуктов «Структуры»</h1>
    <p>Откройте продукт, чтобы прочитать, что получит клиент и как проверить всю работу в его программах. Внутри есть исходная формулировка и ссылки на каждую задачу.</p>
    <p class="note">12 разделов · 166 задач · 187 связей. Один код S может входить в несколько продуктов. Предлагаемые проверки ещё не проводились. Цены и сроки из исходника не утверждены.</p>
    <div id="pfilters"><label>Раздел<select id="chapter"><option value="">Все 12 разделов</option>''' + options + '''</select></label>
    <label>Что проверить<select id="focus"><option value="">Все продукты</option><option value="1">Есть препятствие в задаче</option>
    <option value="2">Нужна проверка на данных</option><option value="mix">Препятствие касается части задач</option></select></label>
    <label>Название, описание или код<input id="pquery" type="search" placeholder="Например, А03.04 или S027"></label>
    <button id="clearprod" type="button">Сбросить</button><output id="nprod" aria-live="polite"></output></div>''']
    codes, stats = [], Counter()
    for product, title, story, check, links in rows:
        number, wording = source[product]
        ref = refs[product]
        sk = sorted(re.findall(r'S\d{3}', ref['Сценарии']))
        if (wording != ref['Оригинал'].strip() or str(number) != ref['Строка 01']
                or f'#L{number})' not in links or sk != re.findall(r'\[(S\d{3})\]', links)
                or sk != sorted(k for k, t in tasks.items() if product in t['Исходные позиции'])
                or any(f"[{k}]({tasks[k]['Файл разбора']})" not in links for k in sk)):
            raise ValueError(f'Source or task mismatch at {product}')
        codes.extend(sk)
        flags = sorted({tasks[k]['Очередь проверки'] for k in sk})
        if '1' in flags and len(flags)>1:
            flags.append('mix')
        stats.update(flags)
        tasks_html = ''.join(f"""<li><a href="Решения_по_166_услугам.html#{k}">{k} · {esc(tasks[k]['Услуга'])}</a>
             <span class="note"> · {esc(tasks[k]['Предварительный формат'])}</span></li>""" for k in sk)
        sources = {}
        for a in candidates:
            inter = sorted(set(sk) & set(re.findall(r'S\d{3}', a['Сценарии'])))
            if inter and a['Ссылка'].startswith('https://') and 'FL' not in a['Поставщик']:
                sources[a['Ссылка']] = a['Поставщик'] + ' · ' + ', '.join(inter)
        for a in suppliers:
            inter = sorted(set(sk) & set(re.findall(r'S\d{3}', a['Связанные коды'])))
            if inter and a['Тип источника']=='Поставщик или документация' and a['Прямая ссылка'].startswith('https://'):
                sources.setdefault(a['Прямая ссылка'], a['ID'] + ' · ' + a['Страница'] + ' · ' + ', '.join(inter))
        lookup = ''.join('<li>'+link(PRODUCTS, url, label)+'</li>' for url, label in sources.items())
        compare = ('<details><summary><b>С чем сравнить · источники прежнего разбора</b></summary><div>'
                   '<p class="note">Эти ссылки относятся к отдельным операциям. Наличие функции не доказывает, что программа заменяет весь продукт или подходит по цене.</p>'
                   '<ul>'+lookup+'</ul></div></details>') if lookup else '<p class="note">Для полного сравнения нужно подобрать вариант и проверить его условия. См. материалы по задачам выше.</p>'
        aid = product.replace('А','A').replace('.', '-')
        original_text = esc(re.sub(r'^\d+\. ', '', wording).replace('**','').replace(chr(96), ''))
        parts.append(f'''<details class="product" id="{aid}" data-section="{product[:3]}" data-tasks="{' '.join(sk)}" data-flags="{' '.join(flags)}">
        <summary><span class="no">{product}</span><b>{esc(title)}</b></summary>
        <div><p>{esc(story)}</p><p><b>Как проверить весь продукт</b></p><p>{esc(check)}</p>
        <p><b>Из каких задач состоит</b></p><ul>{tasks_html}</ul>{compare}
        <details><summary><b>Как записано в каталоге · строка {number}</b></summary>
        <div><p class="note">Исследовательская формулировка. Числа и обещания требуют независимой проверки.</p>
        <p>{original_text}</p></div></details><p class="note"><a href="#{aid}">Ссылка на продукт</a> · {link(PRODUCTS, '../'+original.relative_to(ROOT).as_posix(), 'Файл 01')}</p></div></details>''')
    if len(codes)!=187 or set(codes)!=set(tasks) or (stats['1'],stats['2'],stats['mix'])!=(15,32,9):
        raise ValueError('Check product coverage and update counts in the plan')
    parts.append('<p><a href="Продукты_95.md">Текст для работы в репозитории</a> · <a href="#services">Перейти ко всем задачам</a></p>')
    return ''.join(parts)


def services():
    path = WORK / 'Реестр_работы_166.csv'
    with path.open(encoding='utf-8-sig', newline='') as source:
        entries = list(csv.DictReader(source, delimiter=';'))
    if len(entries) != 166 or {t['Код'] for t in entries} != {f'S{k:03}' for k in range(1,167)}:
        raise ValueError('Missing or duplicated service code')
    counts = Counter(t['Очередь проверки'] for t in entries)
    out = ['''<h1>166 задач в составе продуктов</h1>
    <p>Полное предложение смотрите в разделе <a href="#products">95 продуктов</a>. Здесь сначала видны 14 задач с препятствием. Чтобы увидеть весь список, нажмите «Сбросить». Поиск по коду или названию сразу проверяет все 166 задач.</p>
    <p class="note">Здесь можно читать и искать. Файлы для работы — <a href="Реестр_работы_166.csv">реестр по кодам</a> и <a href="Решения_по_166_услугам.html">разбор с источниками</a>.</p>
    <div id="filters"><label>Очередь<select id="batch"><option value="">Все 166 задач</option>''']
    names = ['Есть препятствие', 'Проверить на данных', 'Внедрение', 'Работа специалиста']
    for k, name in enumerate(names, 1):
        out.append(f'<option value="{k}"'+(' selected' if k==1 else '')+f'>{k}. {name} · {counts[str(k)]}</option>')
    out.append('</select></label><label>Группа<select id="group"><option value="">Все группы</option>')
    for group in sorted({x['Группа для проверки']for x in entries}):
        out.append('<option>'+esc(group)+'</option>')
    out.append('''</select></label><label>Код или название<input id="search" type="search" placeholder="Например, S125"></label>
    <button id="reset" type="button">Сбросить</button><output id="found" aria-live="polite"></output></div>
    <p id="none" hidden>В этой группе нет совпадений. Выберите все группы или сбросьте фильтры.</p>''')
    for row in entries:
        k = row['Код']
        group = row['Группа для проверки']
        parents = ' · '.join('<a href="#'+v.replace('А','A').replace('.', '-')+'">'+v+'</a>'
                             for v in re.findall(r'А\d\d\.\d\d', row['Исходные позиции']))
        fields = [('Открытый вопрос','Вопрос'),('Что проверить','Проверка'),
                  ('Предварительный шаг','Ближайшее действие'),('Почему и что предложить','Предложение'),
                  ('Решение владельца','Решение владельца'),('Кто выполнит','Исполнитель'),
                  ('Условия и основание решения','Основание'),('Связанные коды или общее предложение','Связи'),
                  ('Дата решения','Дата решения')]
        pairs = ''.join(f'<dt>{caption}</dt><dd>{esc(row[key] or "Пока нет решения")}</dd>'
                        for key,caption in fields if row[key] or key=='Решение владельца')
        out.append(f'''<details class="service" data-batch="{esc(row['Очередь проверки'])}" data-group="{esc(group)}">
        <summary><span class="no">{k}</span><b>{esc(row['Услуга'])}</b></summary>
        <div><p class="note">{esc(group)} · {esc(row['Предварительный формат'])} · {esc(row['Статус'])}</p>
        <p>Входит в продукты · {parents}</p>
        <dl>{pairs}</dl><p><a href="Решения_по_166_услугам.html#{k}">Открыть проверку {k} и её источники →</a></p></div></details>''')
    return ''.join(out)

STYLE = """
*{box-sizing:border-box}
:root{--ink:#193236;--acc:#006755;--shade:#e5f1eb;--muted:#496163;--line:#d5dedb}
body{margin:0;background:#f4f6f3;color:var(--ink);font:17px/1.53 "Segoe UI",Arial,sans-serif}
main{width:min(980px,100% - 32px);margin:26px auto 70px}
header{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:0 0 17px;font-size:13px;font-weight:650;letter-spacing:.08em}
header span:first-child{font-size:17px;color:var(--acc)}
nav{display:flex;gap:4px;padding:5px;border:1px solid var(--line);background:#fff;border-radius:12px;flex-wrap:wrap}
a{color:var(--acc);overflow-wrap:anywhere;text-underline-offset:3px}
nav a,.shortcut a{text-decoration:none;border-radius:8px;font-size:15px;font-weight:600;line-height:1.26;padding:12px;flex:1 1 auto;text-align:center}
nav a:hover,.shortcut a{background:var(--shade)}
nav a[aria-current]{background:var(--ink);color:#fff}
h1,h2,h3{letter-spacing:-.025em;line-height:1.17}
h1{font-size:clamp(29px,4.2vw,42px);margin:30px 0 13px}h2{font-size:24px;margin:29px 0 12px}
h3{font-size:21px}p{margin:11px 0}li{margin:8px 0}
.note,#plan h1+p{font-size:14px;color:var(--muted)}
.shortcut{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}
details{margin:10px 0;background:white;border-radius:12px;border:1px solid var(--line)}
summary{display:flex;align-items:center;gap:14px;padding:16px 21px;cursor:pointer;line-height:1.3}
summary b{font-size:18px;font-weight:630;flex:1}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";font-size:23px;color:var(--acc)}details[open]>summary:after{content:"−"}
details[open]>summary{border-bottom:1px solid #e6ece9}
details[open]{border-color:#90b3a5}
.no{font-weight:650;font-variant-numeric:tabular-nums;color:var(--acc)}
details>div{padding:9px 23px 15px}
small{font-size:13px;padding:5px 10px;background:#d7f0dd;border-radius:6px;color:#0c5b43}
.scroll{overflow:auto;background:#fff;border:1px solid var(--line);border-radius:11px;margin:12px 0}
table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.4}
td,th{text-align:left;vertical-align:top;padding:13px 15px;min-width:132px;border-bottom:1px solid #e1e9e6}
th{background:#e5efe9}td:first-child{font-weight:600;width:25%}tr:last-child td{border-bottom:none}
blockquote{background:#fff;padding:6px 21px;margin:15px 0;border-left:4px solid var(--acc)}
dt{margin:14px 0 2px;color:var(--muted);font-weight:650;font-size:14px}dd{margin:1px 0 10px}
#filters,#pfilters{display:flex;flex-wrap:wrap;gap:9px;align-items:flex-end;margin:19px 0}
.product>div details summary b{font-size:15px}.product>div details summary{padding:10px 12px}.product>div details{background:#f8faf8}.product .no{white-space:nowrap}#products ul{padding-left:22px}
label{flex:1 1 190px;font-size:13px;min-width:0;font-weight:600;color:var(--muted)}
input,select,button{display:block;width:100%;min-width:0;margin-top:3px;padding:11px 9px;border:1px solid #bbcaca;background:white;border-radius:7px;color:var(--ink);font-size:15px;height:46px}
button{background:var(--ink);color:white;cursor:pointer;width:auto;padding:8px 14px}
output{width:100%;font-size:14px;color:var(--muted)}
article,#body{overflow-wrap:anywhere}
footer{padding-top:27px;font-size:14px}
@media(max-width:700px){body{font-size:16px}main{width:calc(100% - 26px);margin-top:16px}
nav a{font-size:14px;min-width:40%;padding:10px 4px}summary{gap:9px;padding:14px 13px}summary b{font-size:16px}details>div{padding:6px 14px 13px}header{font-size:11px;letter-spacing:0}header span:first-child{font-size:14px}ol,ul{padding-left:22px}
table,tbody,td,tr{display:block}tr{padding:6px 0;border-bottom:2px solid var(--line)}tr:first-child{display:none}td,td:first-child{width:100%;border:0;padding:6px 13px}td:before{content:attr(data-caption);display:block;font-size:12px;font-weight:600;color:var(--acc)}.shortcut a{min-width:96%}small{padding:4px}}
@media print{body{background:white;color:black;font-size:11pt}nav,.shortcut,footer,#filters,#pfilters{display:none}main{width:100%}details{break-inside:avoid}summary:after{content:""}}
"""
JS = """
const all=s=>[...document.querySelectorAll(s)], id=s=>document.getElementById(s);
const products=all('.product'),pq=id('pquery'),chapter=id('chapter'),focusFilter=id('focus');
const clean=v=>v.toLowerCase().replaceAll('ё','е').replace(/(^|\\s)a(?=\\d)/g,'$1а').trim();
const index=products.map(item=>[item,clean(item.textContent)]);
function pfilter(){
 const words=clean(pq.value).split(/\\s+/);let count=0;
 for(const [item,content] of index){
  const show=(!chapter.value||chapter.value===item.dataset.section)&&(!focusFilter.value||item.dataset.flags.split(' ').includes(focusFilter.value))&&words.every(w=>content.includes(w));
  item.hidden=!show;if(show)count++;
 }
 id('nprod').textContent=count?'Показано '+count+' из 95':'Нет совпадений. Попробуйте снять фильтры.';
}
function resetprod(){pq.value=chapter.value=focusFilter.value='';pfilter()}
pq.oninput=pfilter;chapter.onchange=focusFilter.onchange=pfilter;id('clearprod').onclick=resetprod;
pfilter();
function nav(){
 const key=location.hash.slice(1),product=id(key)?.matches('details.product')?id(key):null;
 const page=product?'products':all('article').some(t=>t.id===key)?key:'plan';
 all('article').forEach(t=>t.hidden=t.id!==page);
 all('nav a').forEach(a=>{if(a.hash==='#'+page)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 if(product){resetprod();product.open=true;product.scrollIntoView()}else window.scrollTo(0,0);
}
const rows=all('.service'),q=id('search'),batch=id('batch'),group=id('group');
const norm=v=>v.trim().toLowerCase().replaceAll('ё','е');
function filter(){
 const word=norm(q.value),code=/^[scс]?\\d{1,3}$/.test(word)?'s'+word.replace(/\\D/g,'').padStart(3,'0'):'';
 let n=0;
 for(const el of rows){
 const name=norm(el.querySelector('summary').textContent);
 const ok=(!batch.value||batch.value===el.dataset.batch)&&(!group.value||group.value===el.dataset.group)&&(code?name.startsWith(code):word.split(/\\s+/).every(t=>name.includes(t)));
 el.hidden=!ok;if(ok)n++;
 }
 id('found').textContent='Показано '+n+' из 166';id('none').hidden=!!n;
}
q.oninput=()=>{if(q.value.trim()){batch.value='';group.value=''}filter()};
batch.onchange=group.onchange=filter;
id('reset').onclick=()=>{q.value=batch.value=group.value='';filter()};
for(const table of all('table')){
 const labels=[...table.querySelectorAll('th')].map(e=>e.textContent);
 for(const row of table.rows)for(const col of row.cells)col.dataset.caption=labels[col.cellIndex];
}
let closed=[];
window.addEventListener('beforeprint',()=>{closed=all('details:not([open])');closed.forEach(t=>t.open=true)});
window.addEventListener('afterprint',()=>closed.forEach(t=>t.open=false));
window.addEventListener('hashchange',nav);nav();filter();
"""


def main():
    blocks = [('plan', 'План работ',plan()),
              ('products','95 продуктов',products()),
              ('services','166 задач',services()),
              ('custom','Своя задача',md(CUSTOM/'README.md',read(CUSTOM/'README.md'))),
              ('research','30 агентств',agency_report()),
              ('open','Что решить',md(WORK/'Открытые_вопросы.md',read(WORK/'Открытые_вопросы.md')))]
    nav = ''.join(f'<a href="#{key}">{title}</a>' for key,title,_ in blocks)
    contents = ''.join(f'<article id="{key}">{body}</article>' for key,_,body in blocks)
    page = f'''<!doctype html><html lang="ru"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
    <title>Структура · План работ и индивидуальные проекты</title><style>{STYLE}</style></head>
    <body><main id="body"><header><span>СТРУКТУРА</span><span>Рабочий документ · 13 декабря 2026</span></header>
    <nav aria-label="Разделы">{nav}</nav>{contents}
    <footer><a href="#body" onclick="window.scrollTo(0,0);return false">К началу раздела ↑</a>
    <p>Автономная копия для чтения. Изменения хранятся в Markdown и реестре CSV. Вложенные файлы открываются из копии репозитория.</p></footer>
    </main><script>{JS}</script></body></html>'''
    DEST.write_bytes((page+'\n').encode('utf-8'))
    print(f'Created {DEST.name} with {len(blocks)} sections')


if __name__ == '__main__':
    main()
