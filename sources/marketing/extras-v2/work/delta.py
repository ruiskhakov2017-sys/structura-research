from evidence import *
from pathlib import Path
import collections,csv,hashlib,sqlite3
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def w(p,s):p.write_text(s,'utf8')
orig=Path('../Stage_Marketing_Research')
orig_q=read(Path('../next/screen.csv'))
r=read(pr/'Page_Queue.csv')
visited=read(db/'attempts.csv')
lookup=collections.defaultdict(list);urlmap={}
for v in visited:
 for k in ['requested','url']:lookup[v['sid'],norm(v[k])].append(v)
for p in P:
 for k in ['requested','url']:urlmap[p['sid'],norm(p[k])]=p['pid']
aliases=get(Path('work/combined.json'))['aliases']
def resolve(v):
 k=v['sid'],norm(v['url']);tr=lookup[k];pid=urlmap.get(k,'')or next((aliases[x['pid']]for x in tr if x['pid']in aliases),'')
 status='В реестре'if pid else 'Попытка без содержимого'if tr else 'Вне прямой проверки'
 if pid and pid in aliases:pid=aliases[pid]
 if pid and pid not in pmap:pid=''
 reason=next((x['error']for x in tr if x['error']),'') if not pid else ''
 if not tr and not pid:
  if v['sid']=='W2-22-15'and '/projects/'in v['url']:reason='Проверить структуру URL после серии 404 в этой ветке'
  elif any(a in v.get('reason','') for a in ('Служебная','Повтор')):reason=v['reason']
  else:reason='Отбор или остановка по ошибкам в ветке. Уточнить доступность и назначение.'
 return dict(sid=v['sid'],aid=v['aid'],url=v['url'],kind=v['kind'],status=status,reason=reason,pid=pid)
prev=[dict(id='Q0-'+str(i),**resolve(v))for i,v in enumerate(orig_q,1)]
dump(pr/'Queue_Review.csv',prev);print('origin',collections.Counter(x['status']for x in prev))
items={};rows=[]
for x in r:
 y=resolve(x);key=(x['sid'],norm(x['url']))
 if key in items:
  t=items[key];t['kind']=' · '.join(dict.fromkeys(t['kind'].split(' · ')+[x['kind']]));continue
 items[key]=dict(id='Q2-'+hashlib.md5(str(key).encode()).hexdigest()[:12],**y)
rows=sorted(items.values(),key=lambda z:(z['status']=='В реестре',z['kind']not in ['Демонстрация','Стоимость','Диагностика','Калькулятор'],z['sid']))
dump(pr/'Queue_By_URL.csv',rows)
seen=collections.Counter()
for x in r:
 i=x['id'];seen[i]+=1
 if seen[i]>1:x['id']+='-'+str(seen[i])
assert len({x['id'] for x in r})==len(r)
dump(pr/'Page_Queue.csv',r)
print('now',len(rows),collections.Counter(x['status']for x in rows))
d1={z['aid']:z for z in read(orig/'14_Database/agencies.csv')};diff=[]
for a in A:
 k=a['aid'];old=d1[k];diff.append(dict(aid=k,agency=a['agency'],country=a['country'],start=old['state'],now=a['state'],pages0=old['pages'],pages=a['pages'],new_pages=a['pages']-int(old['pages']),shots0=old['screens'],shots=a['screens'],new_shots=a['screens']-int(old['screens']),cards0=old['findings'],cards=a['findings'],new_cards=a['findings']-int(old['findings']),source=a['urls'],report='../12_Agency_Reports/'+k+'.md'))
dump(pr/'Changes_440.csv',diff)
audit=read(pr/'Verification.csv');byid={r['id']:r for r in audit}
rank=read(db/'rankings.csv');allrank=collections.defaultdict(list)
for r in rank:allrank[r['finding']].append(r['list'])
groups=[]
for r in F:
 if r['id']not in allrank:continue
 a=byid[r['id']]
 assert a['pid']==r['pid'] and a['url']==r['url'] and a['quote']==r['quote']
 links=allrank[r['id']]
 groups.append(dict(id=r['id'],aid=r['aid'],pid=r['pid'],url=r['url'],title=r['title'],lists=' · '.join(links),source_check=a['match'],media=a['scope'],shot=a['shot']))
dump(pr/'Ranked_Verification.csv',groups)
delta=collections.Counter(x['status']for x in prev);clean=collections.Counter(x['status']for x in rows)
p0=read(orig/'14_Database/researched_pages.csv');pold={p['pid']for p in p0}
print('old pages missing',len(pold-{p['pid']for p in P}))
add=F[:];first=[x['id']for x in read(orig/'14_Database/marketing_findings.csv')]
new=[x for x in add if x['id']not in first];print('new',len(new),len(set(x['aid']for x in new)))
dump(db/'new_findings.csv',[{k:r[k]for k in 'id aid agency category title description pain adapt url shot'.split()}for r in new])
tail=f"""## Изменения второго прохода

Материалы получены по 428 из 440 агентств. Для всех 320 агентств, у которых ранее были страницы без отдельной карточки, добавлено по одному короткому разбору. Повторный доступ к Soluvide позволил добавить ещё одно агентство. Шесть дополнительных разборов посвящены входящим документам и расчётам для STRUCTURA. Итого 329 новых карточек. [Изменения по всем записям](Changes_440.csv) · [Новые разборы](../14_Database/new_findings.csv).

Прошлая очередь содержала 14 379 строк. Из них {delta['В реестре']} связаны с доступной страницей или её вариантом, у {delta['Попытка без содержимого']} есть попытка без полученного содержания, у {delta['Вне прямой проверки']} нет прямой проверки данного варианта адреса. Эти числа не складываются с числом страниц. [Результат по каждой исходной строке](Queue_Review.csv).

В текущем [списке вариантов](Page_Queue.csv) {len(r)} строк, включая пересечения типов и адресов. После нормализации остаётся {len(rows)} адресов. В том числе {clean['В реестре']} относятся к вариантам страниц, {clean['Попытка без содержимого']} имеют попытку без содержания, {clean['Вне прямой проверки']} ещё не проверены напрямую. [Рабочая очередь с причинами и ID](Queue_By_URL.csv). Часть строк digitalgraphiks.ae содержит повторный префикс projects. После серии ответов 404 проверку такой ветки остановили. Часть ссылок служебные или относятся к сайтам с отказом в доступе.

Эта очередь отражает ссылки, обнаруженные на предыдущих этапах, и дополнительные адреса Soluvide. Она не включает все возможные переходы с 20 823 страниц. Обработка страниц программная, выборочная проверка содержимого и иллюстраций проведена отдельно. [Повторная проверка 13 доменов](Retry.csv) сохранила причины прошлых ошибок и результат нового запроса. Для 12 адресов доступного материала всё ещё нет.
"""
for name in ['Research_Progress.md','Research_Log.md','Coverage_Report.md','Continue_Research.md']:
 p=pr/name;s=p.read_text('utf8').split('## Изменения второго прохода')[0].strip()
 s=s.replace('сначала отбирать страницы из Page_Queue.csv','использовать Queue_By_URL.csv с указанием причины и связи с реестром')
 w(p,s+'\n\n'+tail)
w(Path('work/delta.json'),json.dumps(dict(delta=delta,rest=clean,queue=len(rows)),ensure_ascii=False))
print(len(groups),len(rank))
