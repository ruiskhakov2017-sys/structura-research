from renderbiz import *
from PIL import Image,ImageStat
from collections import Counter
import hashlib,shutil,os,urllib.parse as up
w=Path('work');db=base/'14_Database';pr=base/'16_Progress';dest=base/'19_Проверка_очереди'
def g(p):return json.loads(Path(p).read_text('utf8'))
def savecsv(f,rows):
 with f.open('w',encoding='utf-8-sig',newline='')as fp:
  wr=csv.DictWriter(fp,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
def norm(u):return up.unquote(u).split('#')[0].split('?')[0].rstrip('/').lower().replace('://www.', '://')
lst=read(pr/'Queue_By_URL.csv')
known={norm(r['url'])for r in read(db/'researched_pages.csv')};known0=set(known)
a={r['aid']:r['agency']for r in read(db/'agencies.csv')}
sig=set();fact=[]
def link(u,title):
 return '<a href="'+E(u)+'" target="_blank" rel="noopener">'+E(title)+'</a>'
def fig(s):
 return '<a target="_blank" rel="noopener" href="'+s+'"><img loading="lazy" src="'+s+'" width="196" alt="'+s+'"></a>'
def qa(d):
 result=[]
 for t in d.get('shots',[]):
  p=dest/t['file']
  if not p.exists():continue
  with Image.open(p)as im:
   im.draft('RGB',(140,85));thumb=im.convert('L').resize((160,100))
   st=ImageStat.Stat(thumb)
   ok=st.stddev[0]>=5 and max(thumb.histogram())/16000<=.985 and thumb.entropy()>=.3
  if ok:
   nm=t['file'];result.append(nm)
   fact.append(dict(id=nm[:-4],aid=d.get('aid')or d['id'],url=d['url'],row=d['id'],y=t['pos'],file=nm,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 return result
skip=g(w/'lateskip.json')
other={norm(p['url']):p['url'] for p in read(db/'researched_pages.csv')if p['sid']=='W2-22-15'}
for pf in (w/'late').glob('Q*.json'):
 d=g(pf)
 if d.get('sid')=='W2-22-15' and not d.get('error'):other[norm(d['url'])]=d['url']
R=[];bl=[]
for z in lst:
 if z['status']!='Вне прямой проверки':continue
 k=z['id'];p=w/'late'/(k+'.json');d=g(p) if p.exists()else {}
 reason=skip.get(k,'Остановка по ошибкам в ветке')
 stage='Отложено';shots=[];head='';near=''
 if z['sid']=='W2-22-15' and not d:
  near=other.get(norm(z['url'].replace('/projects/','/',1)),'')
  if near:reason='Без повторного префикса есть изученный адрес. Возможное совпадение, прямой переход по варианту не проверялся.'
  elif '/projects/projects/'in z['url']:reason='Двойной префикс projects. Проверить формирование пути.'
 if z['sid']=='W2-13-13'and not d:reason='Остановлено после ответа 429 в этой ветке.'
 if d:
  reason=d.get('error','')
  if not reason and re.search('404|not found|нет такой страницы',d.get('title',''),re.I):reason='Заглушка или ошибка страницы'
  if reason:stage='Ошибка'
  else:
   shots=qa(d)
   head=(d['headings'][0]['t'] if d.get('headings')else d.get('title',''))[:112]
   key=norm(d['url']);key2=hashlib.sha256(d['text'].encode()).hexdigest()
   stage='Повтор'if key in known or key2 in sig else 'Прочитано'
   known.add(key);sig.add(key2)
   bl.append('<article><h3>'+E(a[z['aid']])+' · '+E(z['kind'])+'</h3><div>'+link(z['url'],head or k)+'</div><small>'+k+' · '+stage+'</small><p>'+''.join(fig(m)for m in shots)+'</p></article>')
 R.append(dict(id=k,aid=z['aid'],sid=z['sid'],agency=a[z['aid']],kind=z['kind'],url=z['url'],result=stage,final=d.get('url',''),code=d.get('status',''),reason=reason.split('\n')[0][:130],other_url=near,head=head,forms=len(d.get('forms',[]))if d else '',shots=' '.join(shots)))
savecsv(dest/'Проверка_291.csv',R)
extra1=len(fact)
stats=Counter(r['result'] for r in R)
cases=[
('W2-01-15','Insight AI','Сначала видна заставка с процентом загрузки. Позже появляется заголовок, цифры и шесть направлений. Указана временная недоступность основного сайта.','Не прятать действие за анимацией. Показывать текст и ссылку на учебный заказ до загрузки графики.'),
('W2-02-08','NeuroX AI','На первом экране рядом с обещанием показан диалог. Дальше идут услуги, этапы, отзывы, FAQ и форма с контактным полем и описанием задачи. Раскрыт первый вопрос FAQ.','Вместо декоративного диалога дать проверить один заказ. Сразу под ним объяснить, что потребуется от клиента на старте.'),
('W2-02-13','Serp.kz','На первом кадре доминирует знак компании. При прокрутке идут сетки услуг. В нижней полосе звонка и мессенджера есть отметки о временной недоступности.','Показывать доступный способ связи и конкретную альтернативу в нерабочее время. Доступность самого агентства вне этого экрана не проверялась.'),
('W2-07-08','AI Automation Agency','В верхней части заметны ввод данных, недельная цена и аудит. Далее повторяются пары проблемы и результата, тарифы, этапы и форма.','Показывать исходную и изменённую операцию рядом. Не переносить на свой сайт неподтверждённое ограничение числа мест.'),
('W2-11-10','Productized','После загрузки рядом с заголовком появляется выбор проблемы. Раскрытие меню Services показывает разные направления, которые не были извлечены как обычные адреса.','Для поисковой выдачи и доступности оставить прямые ссылки на ключевые задачи. Контрольное чтение показало, почему один URL не означает одноэкранный сайт.'),
('W2-17-08','AICA Finland','Первый экран с крупной фигурой, затем услуги, отзывы, люди и форма. В пояснении допускается, что человек ещё не знает вид услуги.','Поля «Не знаю, с чего начать» и один пример допустимого описания помогают обратиться без технического задания.'),
('W2-21-10','Rag AI','Диалог с данными показан до преимуществ. Есть сценарии и внешний переход к примеру применения, затем контакт.','Дать вопрос и ответ с видимым источником. Показать поведение при двух версиях документа, прежде чем отправлять пользователя на другой сайт.')]
blocks=[]
for k,n,x,y in cases:
 d=g(w/'lateone'/(k+'.json'));s=qa(d)
 blocks.append('<article><h2>'+link(d['url'],n)+'</h2><p>'+x+'</p><p><b>Для STRUCTURA</b> · '+y+'</p><details><summary>Посмотреть прокрутку · '+str(len(s))+' кадров</summary><p>'+''.join(fig(m)for m in s)+'</p></details></article>')
extra2=len(fact)-extra1
more=[]
for p in sorted((w/'late').glob('W*.json')):
 d=g(p)
 if d.get('error'):continue
 pics=qa(d);more.append('<article><b>'+link(d['url'],a[d['aid']])+'</b><p>'+''.join(fig(t)for t in pics)+'</p></article>')
savecsv(dest/'Снимки.csv',fact)
for p in dest.glob('*.jpg'):
 if not any(t['file']==p.name for t in fact):
  q=w/'rejected'/('late-'+p.name)
  if not q.exists():shutil.move(p,q)
assert len(list(dest.glob('*.jpg')))==len(fact)
for f in fact:
 with Image.open(dest/f['file'])as im:im.verify()
numbers=dict(stats=stats,photos=len(fact),first=extra1,second=extra2,last=len(fact)-extra1-extra2,extra=len(more),same=len(fact)-len({t['sha256']for t in fact}))
save(w/'latecounts.json',json.dumps(numbers,ensure_ascii=False))
print(numbers)
nav='''<div class="toc"><a href="#cases">Прокрутка 7 сайтов</a><a href="#queue">Дополнительные страницы</a><a href="Проверка_291.csv">Реестр 291 адреса</a><a href="Снимки.csv">Реестр кадров</a></div>'''
intro=f"""В исходной очереди после нормализации оставался 291 адрес без прямой проверки. Через браузер открыли ещё {stats['Прочитано']} страниц по новому адресу и содержанию. Отдельно учтены повторы ({stats['Повтор']}), ошибки ({stats['Ошибка']}) и пропущенные адреса ({stats['Отложено']}). Эта проверка проведена после фиксации основной базы и в число 20 823 не входит."""
body=nav+'''<style>article{border-top:1px solid #dfe7ea;margin:16px 0}article p img{margin:5px 5px 0 0;max-width:100%}article p a{display:inline-block}summary{cursor:pointer;color:#166656}</style>
<h2>Два способа объяснить одну задачу</h2>
<p>Проверка бухгалтерских страниц выявила два способа представить одну услугу. <a href="https://aisol.kz/solutions/accounting">AiSol</a> показывает месяц бухгалтерии и моменты, когда становятся заметны расхождения. У <a href="https://www.kt-team.ru/solutions/ai-for-business/ai-roles/accounting">KT.team</a> вход через должность приводит к перечню операций, например к разбору первички или выявлению недостающих документов. Для STRUCTURA стоит дать два входа в одно решение. «Не успеваем закрыть месяц» ведёт к календарю, «Не нашли накладную» ведёт к нужной операции.</p>
<p>При первоначальном отборе часть слов accounting и accountants совпала с началом служебного пути account. В дополнительной проверке учтена граница слова. Страницы с сообщениями об ошибках не включены в выводы. В демонстрации ниже миниатюры открываются локально, названия сайтов ведут в интернет.</p><h2 id="cases">Семь сайтов, где в реестре была одна страница</h2>
<p>Проверены последовательности блоков после загрузки в окне 1440 × 900. Кадры сняты с перекрытием. Отдельные вопросы и меню раскрывались без отправки форм. Отсутствие других ссылок в исходной очереди не гарантирует, что сайт полностью проверен.</p>'''+''.join(blocks)+f'<h2 id="queue">Дополнительные страницы</h2><p>Заголовки и число форм взяты из браузерной разметки. Проверка повторов выполнена по нормализованному адресу и совпадению текста внутри приложения. Проверка иллюстраций — автоматическая и выборочная визуальная. Снимков по адресам очереди {extra1}, в последовательностях прокрутки {extra2}, в повторной выборке главных {len(fact)-extra1-extra2}. Кадры могут показывать разные состояния одного и того же элемента.</p>'+''.join(bl)+'<details><summary>Повторные снимки главных страниц первой волны</summary>'+''.join(more)+'</details>'
page('index','Контрольный просмотр страниц',intro,body,directory=dest)
f=dest/'index.html';save(f,f.read_text('utf8').replace('href="Практика.html','href="../18_STRUCTURA/Практика.html').replace('href="Маршруты.html','href="../18_STRUCTURA/Маршруты.html').replace('href="Цены.html','href="../18_STRUCTURA/Цены.html').replace('href="Демо.html','href="../18_STRUCTURA/Демо.html').replace('href="Регионы.html','href="../18_STRUCTURA/Регионы.html'))
for name in ['Research_Progress.md','Research_Log.md','Coverage_Report.md','Continue_Research.md']:
 p=pr/name;s=p.read_text('utf8').split('## Контрольный просмотр')[0].strip()
 s+='\n\n## Контрольный просмотр\n\n'+intro+' [Приложение 19](../19_Проверка_очереди/index.html) содержит '+str(len(fact))+' дополнительных снимков. Перед следующим проходом объединить Queue_By_URL.csv и [результаты контроля](../19_Проверка_очереди/Проверка_291.csv) по id. Строки со статусами «Прочитано» и «Повтор» повторно загружать не требуется. Вручную сверить ссылки меню, проверить описанные ограничения и динамические переходы. Для доменов с отказом в доступе сохранить причину.\n'
 save(p,s)
