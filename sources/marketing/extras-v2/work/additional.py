from evidence import *
import sqlite3
yes=set([1,2,3,4,5,7,8,9,10,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,36,37,39,40,41,42,44,45,46,48,49,50,51,52,53,54,55,61,63,64,65,67,68,69,71,72,73,76,77,78,79,80,81,82,83,84,85,87,90,91,92,93,94,95,97,98,99,100,101,102,103,104,105,107,108,109,110,111,112,113,114,115,116,118,119,121,122,123,124,125,127,128,129,130,131,132,133,134,136,137,138,139,140,141,142,144,145,146,147,148,150,151,155,156,157,158,159,160,162,164,165,166,167,169,171,172,173,174,175,176,180,181,182,183,184,185,187,193,194,195,197,198,204,206,208,210,211,212,213,215,222,223,227])
yes.update([239, 240, 243, 245, 246, 249, 250, 253])
data=get(Path('work/price.json'));prices=[]
for i,row in enumerate(data,1):
 p=pmap[row['pid']];a,b=raw(p)
 for t in (b,a):
  text=clean(t.get('text',''))
  q=re.search(re.escape(row['text']).replace(r'\ ',r'\s*'),text)
  if q:
   row['text']=q.group();break
 prices.append(dict(id=row['id'],aid=row['aid'],pid=p['pid'],agency=p['agency'],status='Ценовой ориентир' if i in yes else 'Не зачтено по фрагменту',fragment=row['text'],url=p['url'],shot=p['firstShot']))
cands={x['id']:x for x in get(Path('work/cand.json'))}
titles={'K':'Каталоги','Q':'Квизы','D':'Демо'}
modules=[]
for line in Path('work/modules.txt').read_text('utf8').splitlines():
 k,body=line.split('|')
 e=M[k[2:]] if ':' in k else cands[k]
 p=pmap[e['pid']]
 modules.append(dict(id=k.replace(':','-'),aid=p['aid'],pid=p['pid'],agency=p['agency'],kind=titles[k[0]],note=body,url=p['url'],shot=e.get('shot','').removeprefix('../') or p['firstShot']))
calcs=[];trials=[]
for f in sorted(Path('work/probes2').glob('*.json')):
 p=pmap[f.stem];pid=p['pid'];data=[get(f)]
 file=Path('work/probes3')/f.name
 if file.exists():data.append(get(file))
 rows=[]
 for n,r in enumerate(data,1):
  old=r.get('before',[''])[0];new=r.get('after',[''])[0];x=' → '.join(r.get('was',[])[:4]);y=' → '.join(r.get('became',[])[:4])
  status=('Меняются числовые строки' if y and x else 'Изменилось только поле') if r.get('changed') else 'Нет сравнения'
  if r.get('error'):status='Повторная загрузка не удалась'
  if pid in ['W2-19-09-e93fb8f75','W2-20-07-0a4c18f71','W2-09-01-72ca8bf42'] and (n==1 or pid!='W2-20-07-0a4c18f71'):status='Меняется подпись'
  trial=dict(id='T-'+pid+'-'+str(n),aid=p['aid'],pid=pid,agency=p['agency'],status=status,old=old,new=new,before=x,after=y,url=p['url'],shot=p['firstShot'],heading=p['h1'],field='Числовое поле' if r.get('number') else 'Ползунок' if old else 'Не проверено')
  trials.append(trial);rows.append(trial)
 calcs.append(next((r for r in rows if r['status']=='Меняются числовые строки'),rows[0]))
print(collections.Counter(r['kind']for r in modules),len(prices),len(yes),len(trials),len(calcs),len(set(x['aid']for x in calcs)),collections.Counter(r['status'] for r in calcs))
conn=sqlite3.connect(db/'marketing_research.sqlite')
def add(name,rows):
 dump(db/(name+'.csv'),rows)
 keys=list(rows[0]);conn.execute('DROP TABLE IF EXISTS '+name)
 suffix={'id':' PRIMARY KEY','aid':' REFERENCES agencies(aid)','pid':' REFERENCES researched_pages(pid)'}
 conn.execute('CREATE TABLE '+name+'('+','.join('"'+k+'" TEXT'+suffix.get(k,'') for k in keys)+')')
 conn.executemany('INSERT INTO '+name+' VALUES ('+','.join('?'*len(keys))+')',[[r[k]for k in keys]for r in rows])
add('price_review',prices);add('module_review',modules);add('calculator_review',calcs);add('calculator_tests',trials)
conn.commit();conn.close()
out=[]
def tab(name,heads,widths,data,fields):
 cols=heads.split('|');assert len(cols)==len(widths)==len(fields.split())
 out.append(dict(name=name,columns=cols,widths=widths,rows=[[r[k] for k in fields.split()]for r in data]))
for k in titles.values():tab(k,'Агентство|Наблюдение и применение|Страница|Кадр страницы|ID разбора|ID агентства|ID страницы',[26,91,16,19,18,18,28],[r for r in modules if r['kind']==k],'agency note url shot id aid pid')
for name,rows in [('Калькуляторы',calcs),('Попытки пересчёта',trials)]:
 tab(name,'Агентство|Наблюдение|Ввод до|Ввод после|Строки до|Строки после|Поле|Страница|Кадр страницы|Заголовок|ID теста|ID агентства|ID страницы',[27,35,13,13,48,48,19,17,18,39,32,18,27],rows,'agency status old new before after field url shot heading id aid pid')
tab('Цены','Агентство|Решение|Исходный фрагмент|Страница|Кадр страницы|ID разбора|ID агентства|ID страницы',[28,32,75,18,19,18,18,28],prices,'agency status fragment url shot id aid pid')
notes=[
'Наблюдения относятся к показанным страницам 12 декабря 2026 года. На вкладках с каталогами, квизами и демо указаны прочитанные примеры, включая описания запуска. Проверка не включала прохождение всех шагов или отправку форм.',
'Цены. По одному приоритетному фрагменту от каждого из 254 агентств с совпадением в ценовой выборке. Отобрано 171 ориентиров на услуги или продукты, включая ставки, подписки и обучение. Сторонние лицензии, бюджеты клиента и неоднозначные фрагменты пропускались. Срез включает сопутствующие услуги. Отказ от зачёта не означает отсутствия прайса на сайте.',
'Калькуляторы. Выборка из страниц с полями и экспертных карточек. На каждый адрес дан один наиболее информативный опыт. Все попытки вынесены отдельно. Меняли одну величину на шаг клавиатуры, сохранив до четырёх коротких строк с изменившимися числами с каждой стороны. Переход между строками отмечен стрелкой. Часть значений может изменяться сама из-за анимации.',
'Нет сравнения означает, что при повторном обращении видимое стандартное поле не найдено или значение не изменилось. Нельзя заключить, что инструмент не работает. Снимки показывают страницу на момент первоначального сбора. Пробы выполнены отдельно.',
'Страницы и ID привязаны к основному реестру. Подборка пересекается с карточками, поэтому её размер нельзя добавлять к числу находок. Бесплатные шаблоны и библиотеки сценариев включены в каталоги.']
tab('Как читать','№|Метод и ограничения',[8,115],[dict(i=n,s=x)for n,x in enumerate(notes,1)],'i s')
Path('work/books/17_Проверка_цен_и_инструментов.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')
(root/'15_Methodology'/'Цены_и_инструменты.md').write_text('# Проверка цен и инструментов\n\n'+'\n\n'.join(notes),'utf8')
readme=root/'README.md'
readme.write_text(readme.read_text('utf8').split('## Дополнительная проверка')[0].strip()+'\n\n## Дополнительная проверка\n\n[Книга 17](17_Проверка_цен_и_инструментов.xlsx) содержит 171 ценовых ориентиров и ещё 83 совпадений, исключённых при проверке, 51 страницу расчётов, 16 каталогов, 15 опросников и 7 примеров демонстраций. [Критерии отбора](15_Methodology/Цены_и_инструменты.md). [Проверка источников](16_Progress/Verification.csv). [Контроль файлов](16_Progress/Verification.md).\n','utf8')
