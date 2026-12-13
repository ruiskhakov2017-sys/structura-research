from pathlib import Path
import re, json, collections,sys
def get(p):return json.loads(Path(p).read_text('utf8'))
base=Path('STRUCTURA_II');dst=base/'work';db=base/'Stage_Marketing_Research/14_Database'
def read(p):return Path(p).read_text('utf8')
def w(p,s):Path(p).write_text(s,'utf8')
tpl=read('next/principles.txt').splitlines();assert len(tpl)==32
tax=read('work/taxonomy.txt').splitlines()
P=get('work/combined.json')['pages'];w(dst/'original_ids.json',json.dumps(list(P)))
chosen=get('next/chosen.json');out=[]
assert len(set(i['aid']for i in chosen))==320
for n,x in enumerate(chosen,1):
 assert n==x['i']
 code='MORE'+str(n);m=x['m']-1;tax[m]+=' '+code
 category,principle,strong,weak,example=tpl[m].split('|')
 p=P[x['pid']];k=x['kind']
 where={'price':'Условия и цены','hero':'Заголовок и вводный текст','pain':'Фрагмент о задаче или результате','headings':'Заголовки страницы'}[k]
 desc=x['title']+'. '+where+' — «'+x['quote']+'».'
 if k=='hero' and category!='Недостаток':category='Первый экран' if p['kind']=='Главная' else category
 if m+1==11 and not re.search('калькул|расч[её]т|счита|посчит',x['title'].casefold()):category='Возражения'
 if m+1==8 and not re.search('калькул|расч[её]т|счита|посчит',x['title'].casefold()):category='Финансовые потери'
 out.append(dict(id=code,aid=x['aid'],url=x['url'],agency=x['agency'],title=x['title'],quote=x['quote'],category=category,description=desc,pain=x['pain'].rstrip('.')+'.',principle=principle+'.',strong=strong,weak=weak,adapt=x['adapt'].rstrip('.')+'.',example=example,place='',location=p['kind']+' · '+where,filename=x['filename']))
w(db/'expert_more.jsonl',''.join(json.dumps(t,ensure_ascii=False)+'\n' for t in out))
w(dst/'taxonomy.txt','\n'.join(tax)+'\n')
def patch(f,*pairs):
 t=read(Path('work')/f)
 for a,b in pairs:
  assert a in t,a
  t=t.replace(a,b)
 w(dst/f,t)
patch('combine.py',("'ux','design','plus']:","'ux','design','plus','more']:"),("byurl={};","original=set(get(Path('work/original_ids.json')))\nbyurl={};"),("!='Главная',not kv[1]","!='Главная',kv[0] not in original,not kv[1]"),("p=resolve(r.get('aid',''),r['url'])","p=resolve(r.get('aid',''),r['url'])\n  if part=='more':\n   p=unique[byurl[next(s for s,a in aidof.items() if a==r['aid'] and (s,key(r['url'])) in byurl),key(r['url'])]]\n   assert p['aid']==r['aid'],(name,r['aid'],p['aid'])"),('  experts.append(r)',"  if part=='more' and 'рендером' not in r['check']:r['check']='Сверка с сохранённым текстом'\n  experts.append(r)"))
patch('output.py',('Экспертная часть — {cards} карточки по {manual} агентствам, {cardShots} с иллюстрацией. У {noConclusions} агентств есть доступные материалы без отдельной экспертной карточки. По ним первичная разметка и снимки ждут ручной проверки.','Всего карточек — {cards}, с иллюстрациями — {cardShots}. Охват — {manual} агентств. В первом проходе собрано 192 разбора. Во втором добавлено 320 коротких разборов с оригинальной фразой, интерпретацией проблемы и предложением для STRUCTURA. Сильные стороны, риски и вопросы для проверки в коротких разборах даны на уровне семейства приёмов.'),('агентства без ручной карточки, формы','проверка полноты досье, формы'),('# STRUCTURA. Маркетинговое исследование сайтов','# STRUCTURA. Маркетинговое исследование сайтов\n\nВторой проход. [Исследование под бизнес](18_STRUCTURA/Практика.html) · [Учебные демонстрации](18_STRUCTURA/Демо.html) · [Общий указатель](../00_Открыть.html)'))
patch('docs.py',('Вручную отобрано {findings} наблюдения по {expert} агентствам.','Подготовлено {findings} разборов по {expert} агентствам, включая 320 коротких карточек.'))
patch('books.py',('VIS19 CIS10 CIS37 WORLD4','VIS19 CIS10 MORE168 WORLD4'))
patch('verify.py',('len(F)==192','len(F)==512'))
patch('prepare.py',("if not keys:keys=list(dict.fromkeys(k for r in rows for k in r))","if not keys:keys=list(dict.fromkeys(k for r in rows for k in r))"),("F.sort(key=lambda f:", "F.sort(key=lambda f:"))
print(len(out),len(tax),len(P),len(set(r['title']for r in out)),out[167]['title'])