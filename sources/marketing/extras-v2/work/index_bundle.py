from readable import *
db=base/'14_Database'
ag=read(db/'agencies.csv');pr={r['aid']:r for r in read(db/'price_review.csv') if r['status']=='Ценовой ориентир'};sites=read(db/'sites.csv')
items=[];rows=[]
for a in ag:
 c=a['country'].split(',')[0]
 if c not in ('Россия','Казахстан','Беларусь'):continue
 k=a['aid'];state='Есть разбор'if int(a['findings']) else 'Без карточки' if int(a['pages']) else 'Нет доступа'
 s=[r for r in sites if r['aid']==k];p=pr.get(k)
 rec={'ID':k,'Агентство':a['agency'],'Страна':c,'Состояние':state,'Страниц':a['pages'],'Карточек':a['findings'],'Снимков':a['screens'],'Основной сайт':s[0]['url'],'Дополнительный сайт':s[1]['url']if len(s)>1 else '','Ценовой ориентир':p['fragment']if p else '','Источник цены':p['url']if p else '','Досье':'../Stage_Marketing_Research/12_Agency_Reports/'+k+'.md'}
 rows.append(rec)
rows.sort(key=lambda r:(['Без карточки','Есть разбор','Нет доступа'].index(r['Состояние']),r['Страна'],r['Агентство']))
assert len(rows)==74 and sum(r['Состояние']=='Без карточки'for r in rows)==34 and sum(bool(r['Источник цены'])for r in rows)==52
with (home/'Три_страны.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader()
 for r in rows:w.writerow({k:("'"+v if v.startswith(('@','=','+','-'))else v)for k,v in r.items()})
for r in rows:
 name=E(r['Агентство']);state=r['Состояние'];c=r['Страна'];key=r['ID'];extra=''
 if r['Дополнительный сайт']:extra=' · <a target="_blank" rel="noopener" href="'+E(r['Дополнительный сайт'])+'">2-й сайт</a>'
 price=('<a target="_blank" rel="noopener" href="'+E(r['Источник цены'])+'">Открыть источник</a><br>'+E(r['Ценовой ориентир']))if r['Источник цены']else '—'
 items.append(f"""<tr data-country="{c}" data-state="{state}" data-price="{int(bool(r['Источник цены']))}"><td><b>{name}</b><br><span class="small">{key}</span><br><a target="_blank" rel="noopener" href="{E(r['Основной сайт'])}">Сайт</a>{extra} · <a href="{r['Досье']}">Досье</a></td><td>{c}<br>{state}</td><td>{r['Страниц']}</td><td>{r['Карточек']}</td><td>{price}</td></tr>""")
body="""<p>В начале списка — 34 агентства, по которым получены материалы, но ещё нет подробных карточек. У 39 есть разборы. У одного агентства доступ к сайту был ограничен.</p>
<div class="btns"><select aria-label="Страна" id="c"><option value="">Все страны</option><option>Россия</option><option>Казахстан</option><option>Беларусь</option></select>
<select aria-label="Статус" id="s"><option value="">Все статусы</option><option>Без карточки</option><option>Есть разбор</option><option>Нет доступа</option></select>
<input type="search" placeholder="Поиск по таблице" aria-label="Поиск" id="q"><button id="clr">Сбросить</button></div>
<label><input type="checkbox" id="cost"> Только с ценовым ориентиром</label>
<p id="status" aria-live="polite"></p><p class="small">Цены включают смежные услуги, ставки и подписки. Прочерк означает, что фрагмент не вошёл в ценовую подборку. Откройте источник для проверки актуального предложения. <a href="Три_страны.csv">Таблица CSV</a></p>
<div class="scroller"><table class="country"><thead><tr><th>Агентство</th><th>Страна и статус</th><th>Страниц</th><th>Карточек</th><th>Фрагмент с ценой</th></tr></thead><tbody>"""+''.join(items)+"""</tbody></table></div>
<script>
const el=id=>document.getElementById(id),all=Array.from(document.querySelectorAll('tbody tr'));
function update(){let n=0;for(const row of all){row.hidden=!!((el('c').value&&row.dataset.country!==el('c').value)||(el('s').value&&row.dataset.state!==el('s').value)||(el('cost').checked&&row.dataset.price!='1')||!row.textContent.toLowerCase().includes(el('q').value.trim().toLowerCase()));if(!row.hidden)n++}el('status').textContent='Показано '+n+' из '+all.length}
for(const id of ['s','c','q','cost'])el(id).addEventListener('input',update);el('clr').onclick=()=>{for(const id of ['s','c','q'])el(id).value='';el('cost').checked=false;update()};update()
</script>"""
save(home/'Три_страны.html',render('Россия, Казахстан и Беларусь','УКАЗАТЕЛЬ　 /　 12.12.2026','74 агентства · 76 доменов · 52 ценовых ориентира',body,'regional'))
tiles=[('Обзор/Ответ.html','Выводы из чата','Все 11 разделов ответа с таблицами, подборками и ссылками на источники.'),('Stage_Marketing_Research/02_Визуальная_библиотека/index.html','Визуальная библиотека','192 карточки. Открывайте примеры и добавляйте их в свой будущий сайт.'),('Обзор/Дальнейшее_исследование.html','Что можно исследовать дальше','Пять задач и пояснение, какие решения они помогут принять.'),('Обзор/Три_страны.html','Россия, Казахстан и Беларусь','Отбор по 74 агентствам, статусу разбора и доступным ценам.'),('Stage_Marketing_Research/09_Стратегические_рекомендации_STRUCTURA.pdf','Рекомендации для STRUCTURA','Разбор 28 вопросов о структуре сайта и продаже услуг.'),('Stage_Marketing_Research/11_Полный_аналитический_отчёт.pdf','Аналитический отчёт','Наблюдения, аргументы, методика и ограничения исследования.'),('Stage_Marketing_Research/02_Визуальная_библиотека/screens.html','Галерея скриншотов','7 070 кадров. Фильтры по агентству, странице и типу блока.'),('Stage_Marketing_Research/Путеводитель.md','Путеводитель','Подборки со ссылками на локальные карточки и скриншоты.')]
body='<div class="tiles">'+''.join(f'<a href="{u}"><b>{t} ↗</b><span>{b}</span></a>'for u,t,b in tiles)+'</div><p><a href="Обзор/Ответ.pdf">Выводы в PDF</a>　·　<a href="Обзор/Ответ_из_чата.md">Дословный ответ</a>　·　<a href="Обзор/Дальнейшее_исследование.pdf">Пояснение в PDF</a></p>'
body+='<h2>Семь книг Excel</h2><ul>'+''.join(f'<li><a href="{x.as_posix()}">{x.stem.replace("_"," ")}</a></li>'for x in sorted(base.glob('*.xlsx')))+'</ul>'
body+="""<h2>Как устроен комплект</h2><p><b>Stage_Marketing_Research</b> содержит исходную сборку с досье по 440 агентствам, файлами Word и PDF, таблицами, снимками, методикой и очередью. Для просмотра используйте файлы в этой папке. <a href="Stage_Marketing_Research/README.md">Описание</a> · <a href="Stage_Marketing_Research/16_Progress/Verification.md">Контроль качества</a>.</p>
<p><b>Обзор</b> содержит сохранённый ответ, разъяснения и указатель по трём странам. В HTML ссылки ведут к соседним файлам. В дословном Markdown оставлены пути и обозначения из чата. В PDF активны ссылки на сайты агентств.</p>
<p><b>work</b> содержит рабочие копии таблиц до финального оформления, промежуточную разметку и тексты страниц, программы, журналы и технические проверки. Каталоги rejected и qa_archive хранят отбракованные кадры и тестовые примеры. Используйте основные данные из <a href="Stage_Marketing_Research/14_Database/">14_Database</a>. Скрипты для чтения комплекта запускать не требуется.</p>
<p><b>Stage_Marketing_Research.zip</b> — отдельная копия первой сборки. Её содержимое уже распаковано в одноимённой папке. <a href="Реестр_SHA256.csv">Полный перечень файлов с контрольными суммами</a>.</p>
<p class="small">Это промежуточное исследование. По всем 442 доменам есть результат попытки, 429 изучены частично. Для 107 агентств сделаны подробные карточки. Перед переносом личного отбора в другой браузер экспортируйте его из библиотеки в JSON.</p>"""
save(Path('00_Открыть.html'),render('Исследование сайтов агентств','АРХИВ　 /　 12.12.2026','Распакуйте весь ZIP в одну папку. Начните с выводов или сразу переходите к примерам. Внешние сайты требуют подключения к интернету.',body,'start',True))

