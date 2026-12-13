from pathlib import Path
import shutil,json,re
src=Path('work/readable.py').read_text('utf8')
code=src[:src.index(' title,sub,desc=')]+"""
 return '<div class="toc">'+''.join(toc)+'</div>'+''.join(result)
"""
code=code.replace("if mode=='plan':","if mode=='plan':").replace("if depth==1:continue","if depth==1:continue").replace("if depth==1:\n    sec+=1","if depth==1:\n    sec+=1")
exec(code)
home=base/'18_STRUCTURA'
style+="""
.toc{margin:18px 0 0}.toc a{background:#edf5f4;padding:9px 13px;border-radius:4px}
h2,h3{break-after:avoid}tr{break-inside:avoid}p,li{orphans:3;widows:3}
.scroller {margin:14px 0} td,th{overflow-wrap:anywhere}
.tilex{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:12px}.tilex div{background:#e8f4f1;padding:13px;border-radius:6px;line-height:1.3}.tilex b{font-size:1.65rem;display:block;color:#12695e}
@media(max-width:720px){.tilex{grid-template-columns:repeat(2,1fr)}h1{overflow-wrap:anywhere}.scroller table{min-width:630px}p,li{overflow-wrap:anywhere}nav{gap:7px}.intro{padding:18px}}
@media print{.toc,header,.noprint{display:none}.scroller{overflow:visible}table{font-size:9pt}thead{display:table-header-group}td,th{padding:5px 7px}article,blockquote{break-inside:avoid}h2,h3{break-after:avoid}}
"""
def page(name,title,subtitle,body,kind='plan',directory=home):
 top=directory==Path('.');p='Stage_Marketing_Research/18_STRUCTURA/' if top else '';b='Stage_Marketing_Research/' if top else '../'
 links=[('00_Открыть.html' if top else '../../00_Открыть.html','Состав архива'),(p+'Практика.html','Стратегия'),(p+'Демо.html','Демо'),(p+'Цены.html','Цены'),(p+'Маршруты.html','Путь клиента'),(p+'Регионы.html','Три страны'),(b+'02_Визуальная_библиотека/index.html','Библиотека')]
 doc=render(title,'ВТОРОЙ ПРОХОД　 /　12.12.2026',subtitle,body,kind)
 doc=doc.split('<nav>')[0]+'<nav>'+''.join(f'<a href="{u}">{label}</a>'for u,label in links if u!=name+'.html')+'</nav>'+doc.split('</nav>')[1]
 save(directory/(name+'.html'),doc.replace('<body class=','<body id="top" class='))
def mk():
 for n,sub in [('Практика','Стратегия для одного исполнителя. Вход через конкретный заказ, границы цены, доверие, демонстрации, архитектура каталога и первый рекламный тест.'),('Цены','Состав услуг, валюты и условия. Отдельно разобраны 14 предложений в России и ещё по пять в Казахстане и Беларуси.'),('Маршруты','Десять маршрутов с главной страницы. Что видно до контакта, какие вопросы задают и что может остановить посетителя.'),('Передача','Образец для обсуждения с заказчиком. Порядок проверки и состав материалов.')]:
  title=(home/(n+'.md')).read_text('utf8').splitlines()[0].lstrip('# ')
  body=article(n+'.md',n,'plan').replace('Передача.md','Передача.html')
  body=re.sub(r'[(]?(?:<p>)?<!--.*?-->','',body)
  body=re.sub(r'\x60([^\x60]+?)\x60',r'<code>\1</code>',body)
  page(n,title,sub,body)
 s=Path('work/readpdf.cjs').read_text('utf8').replace('Обзор/','Stage_Marketing_Research/18_STRUCTURA/').replace("['Ответ','Дальнейшее_исследование']","['Практика','Цены','Маршруты']")
 Path('work/bizpdf.cjs').write_text(s,'utf8')
def reg():
 root=base/'14_Database';A={r['aid']:r for r in read(root/'agencies.csv')};F=read(root/'marketing_findings.csv')
 ref=read(Path('../Обзор/Три_страны.csv'));pr={r['aid']:r for r in read(root/'price_review.csv')if r['status']=='Ценовой ориентир'}
 labels={
 'Ставка за час':'W2-02-10 W2-01-24 W2-03-08 W2-01-22',
 'Команда за месяц':'W1-37',
 'Ежемесячный тариф':'W2-01-18',
 'Обучение':'W1-39 W1-46 W1-32',
 'Обследование':'W1-45',
 'Пилот':'W2-01-25 W2-01-07 W2-01-11',
 'Внедрение и отдельный пилот':'W2-01-02',
 'Сайт или CMS':'W2-03-09 W2-02-12 W2-01-29 W2-03-01 W2-02-07 W1-47',
 'Текст':'W2-03-07',
 'Смежная разработка':'W2-01-13 W2-01-10 W2-02-02 W1-34',
 'Внедрение или решение':'W2-03-02 W2-02-04 W2-02-06 W2-01-30 W1-41 W2-01-08 W2-01-06 W2-02-14 W2-02-11 W2-02-03 W1-36 W2-01-03 W2-01-12 W1-43 W2-01-26 W2-01-05 W2-01-04 W2-01-21',
 'Проектный ориентир':'W2-03-10 W2-03-11 W1-35 W2-01-01'}
 cats={a:k for k,ids in labels.items()for a in ids.split()}
 rows=[];trs=[]
 for r in sorted(ref,key=lambda x:(['Россия','Казахстан','Беларусь'].index(x['Страна']),x['Агентство'].lower())):
  i=r['ID'];a=A[i];arr=[x for x in F if x['aid']==i];x=next((x for x in arr if x['id'].startswith('TASK')),arr[0] if arr else {})
  y=pr.get(i,{});typ=cats.get(i,'Состав уточнить') if y else 'Нет подтверждения';url=x.get('url','');pic=x.get('shot','')
  rows.append([i,a['agency'],r['Страна'],a['state'],a['pages'],len(arr),a['screens'],x.get('title',''),x.get('adapt',''),url,pic,typ,y.get('fragment',''),y.get('url',''),'../12_Agency_Reports/'+i+'.md'])
  def link(u,t):return f'<a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a>' if u else ''
  one=link('../02_Визуальная_библиотека/index.html#finding='+x['id'],x['title'])if x else 'Нет доступа'
  links=' · '.join(v for v in [link(url,'Сайт'),link(pic,'Снимок'),link(rows[-1][-1],'Досье')]if v)
  price=('<b>'+E(typ)+'</b><br>'+link(y['url'],y['fragment']))if y else 'В выборке нет подтверждения'
  trs.append(f'<tr data-p="{int(bool(y))}" data-c="{r["Страна"]}"><td>{E(a["agency"])}<br><small>{i} · {r["Страна"]}</small><br>{links}</td><td>{one}<p>{E(x.get("adapt",""))}</p></td><td>{price}</td><td>{a["pages"]} / {len(arr)} / {a["screens"]}</td></tr>')
 with (home/'Регионы.csv').open('w',encoding='utf-8-sig',newline='')as f:
  wr=csv.writer(f,delimiter=';');wr.writerow('ID|Агентство|Страна|Состояние|Страниц|Карточек|Снимков|Выбранный приём|Что проверить|Страница|Кадр|Что оценивается|Один ценовой фрагмент|Источник цены|Досье'.split('|'));wr.writerows(rows)
 page('Регионы','Три страны. 74 агентства','Для 73 доступных агентств есть разбор. В последней колонке указаны страницы, карточки и снимки. В таблице показан один приём на компанию. Все разборы — в досье.',
 """<div class="tilex"><div><b>46 / 46</b>Россия</div><div><b>16 / 16</b>Казахстан</div><div><b>11 / 12</b>Беларусь</div><div><b>53 / 74</b>Ценовой ориентир</div></div>
 <p>У 34 российских, 12 казахстанских и 7 белорусских агентств отобран хотя бы один ценовой ориентир. Включены ставки, подписки, обучение и другие услуги. Один фрагмент не описывает всю линейку компании. Пустое поле не доказывает отсутствие цены. <a href="Цены.html">Сравнение 24 предложений</a> · <a href="Регионы.csv">Скачать таблицу</a></p>
 <div class="btns"><input id="q" placeholder="Поиск по названию или задаче" aria-label="Поиск"><select id="where" aria-label="Страна"><option value="">Все страны</option><option>Россия</option><option>Казахстан</option><option>Беларусь</option></select><select id="which" aria-label="Цены"><option value="">Все записи</option><option value="1">Есть цена</option><option value="0">Нет подтверждения</option></select><b id="num"></b></div>
 <div class="scroller"><table style="font-size:.87rem;min-width:790px"><thead><tr><th style="width:22%">Агентство</th><th style="width:36%">Пример и применение</th><th>Что оценено и источник</th><th style="width:12%">Объём</th></tr></thead><tbody>"""+''.join(trs)+"""</tbody></table></div>
 <script>const q=document.querySelector('#q'),wh=document.querySelector('#where'),sel=document.querySelector('#which');function draw(){let n=0;for(let r of document.querySelectorAll('tbody tr')){r.hidden=(wh.value&&wh.value!==r.dataset.c)||(sel.value&&sel.value!==r.dataset.p)||!r.textContent.toLowerCase().includes(q.value.toLowerCase().trim());if(!r.hidden)n++}document.querySelector('#num').textContent=n+' из 74'};for(let f of [q,wh,sel])f.oninput=draw;draw()</script>""")
 assert len(rows)==74 and sum(int(bool(r[9])) for r in rows)==73 and sum(bool(r[12])for r in rows)==53
if __name__=='__main__':mk();reg()