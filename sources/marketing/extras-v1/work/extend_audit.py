from evidence import *
from features import rules
import sqlite3
conn=sqlite3.connect(db/'marketing_research.sqlite')
def add(name,rows):
 keys=list(rows[0]);conn.execute('DROP TABLE IF EXISTS '+name)
 suffix={'id':' PRIMARY KEY','aid':' REFERENCES agencies(aid)','pid':' REFERENCES researched_pages(pid)','sid':' REFERENCES sites(sid)'}
 conn.execute('CREATE TABLE '+name+'('+','.join('"'+k+'" TEXT'+suffix.get(k,'') for k in keys)+')')
 conn.executemany('INSERT INTO '+name+' VALUES ('+','.join('?'*len(keys))+')',[[r[k]for k in keys]for r in rows])
 for r in rows:
  for k,v in r.items():
   if isinstance(v,str)and v.startswith(('@','=','+','-')):r[k]="'"+v
 dump(db/(name+'.csv'),rows)
q=list(csv.DictReader((pr/'Page_Queue.csv').open(encoding='utf-8-sig')))
v=list(csv.DictReader((db/'attempts.csv').open(encoding='utf-8-sig')))
routes=collections.defaultdict(list);pages=collections.defaultdict(list);attempts=collections.defaultdict(list)
for keys,table in [(q,routes),(P,pages),(v,attempts)]:
 for r in keys:table[r['sid'],r['kind']].append(r)
typ=[];smap={r['sid']:r for r in H};patterns=[];open_set={norm(r['requested'])for r in v}
for i,(sid,k)in enumerate(sorted(set(routes)|set(pages)|set(attempts)),1):
 a=smap[sid];rest=routes[sid,k];seen=pages[sid,k];tries=attempts[sid,k];new=[r for r in rest if norm(r['url'])not in open_set]
 typ.append(dict(id='TY'+str(i),sid=sid,aid=a['aid'],agency=a['agency'],kind=k,kept=len(seen),captured=sum(bool(r['nShots']) for r in seen),tried=len(set(r['requested']for r in tries)),outside=len(rest),untried=len(new),first=seen[0]['url'] if seen else '',next_url=new[0]['url']if new else ''))
 groups=collections.defaultdict(list)
 for r in seen:
  form=re.sub(r'\d+','#',r['headingOrder'].casefold()).split(' · ')[1:5]
  if len(form)>=3:groups[tuple(form)].append(r)
 for heads,cluster in groups.items():
  if len(cluster)<2:continue
  cluster.sort(key=lambda t:(not t['nShots'],t['pid']));n='TP'+str(len(patterns)+1)
  for j,r in enumerate(cluster,1):
   patterns.append(dict(id=n+'-'+str(j),pattern=n,pid=r['pid'],sid=sid,aid=a['aid'],agency=a['agency'],kind=k,shared=' · '.join(heads),size=len(cluster),sample='Пример' if j==1 else 'Совпадение',url=r['url'],shot=r['firstShot']))
add('page_type_coverage',typ);add('repeated_headings',patterns)
print(len(typ),len(patterns),len(set(r['pattern']for r in patterns)),sum(t['untried']for t in typ),flush=True)
rows=[];by=collections.defaultdict(list);rowsigs=set()
labels=[('Звонки и продажи','пропущ|заказ|звон|заявк|клиент|сделк|ответ|лид[аыуеов]|call|lead|repl|customer|book|response|sales|opportunit|kunde|anruf|bestell|klant|llamad|client|appel|vendit'),('Документы и ввод','сче[тт]|счёт|ввод|прайс|перепеч|документ|заказ|invoice|pdf|data entry|document|spreadsheet|excel|factur|rechnun|daten|saisie|fattur|factuur'),('Потери и расходы','деньг|прибыл|выручк|стоим|расход|плат|revenue|money|cost|expens|waste|geld|kost|perd|coût|verlust|uitgave'),('Время','час|минут|врем|опозд|задерж|долго|очеред|hour|slow|late|minute|time|week|zeit|stund|tijd|tempo|heures|temps|horas|timer'),('Рутина и разрывы','ручн|рутин|перекл|разрозн|теря|manual|manuell|repet|bottleneck|silo|handmatig|copies|copy|paste|répétiti|workflow|tâches|powtarz|ręcznie')]
expr=re.compile('|'.join('(?:'+rules[k].pattern+')'for k in ['Боли','Финансовые потери','Потери времени','Скрытый спрос']),re.I)
for p in P:
 if not any(t in p['signals'] for t in ['Боли','Потери времени','Финансовые потери','Скрытый спрос']):continue
 a,b=raw(p);source=b if b.get('text')and not b.get('error')else a
 parts=re.split(r'(?:(?<=[.?!…])\s+|\n+)',source.get('text','')[:39000].replace('?\n','? \n').replace('? ','? \n').replace('! ','! \n'))
 parts=[clean(t).strip(' ·.→–-')for t in parts]
 for t in parts:
  if len(t)<21 or len(t)>240 or not 5<=len(t.split())<=21 or not expr.search(t) or re.search('cookie|privacy|legal|https|@|[{}]|©',t,re.I):continue
  group=next((k for k,pat in labels if re.search(pat,t,re.I)),'Выбор и готовность')
  score=int(p['kind']=='Главная')*4+int(bool(p['nShots']))*2+int(t.endswith('?'))*5+int(bool(re.search(r'\d',t)))+int(p['kind'] in ['Услуги','Продукты','Диагностика','Калькулятор'])*2+int(group in ['Звонки и продажи','Документы и ввод'])*2
  by[p['aid']].append((score,t,group,p))
for aid,items in by.items():
 used=set();pages_seen=set()
 for score,t,group,p in sorted(items,key=lambda v:-v[0]):
  key=cleanquote(t)
  if group in used or p['pid'] in pages_seen or key in rowsigs:continue
  rowsigs.add(key);used.add(group);pages_seen.add(p['pid'])
  rows.append(dict(id='FR'+str(len(rows)+1),aid=aid,sid=p['sid'],pid=p['pid'],agency=p['agency'],group_hint=group,form='Вопрос' if t.endswith('?') else 'Фрагмент',original=t,url=p['url'],page_type=p['kind'],shot=p['firstShot'],status='Автоотбор. Уточнить контекст и адресата.'))
  if len(used)>=2:break
add('pain_language',rows)
conn.commit();conn.close()
print(len(rows),len({r['aid']for r in rows}),sum(r['form']=='Вопрос' for r in rows))
meta=dict(templates=len(set(r['pattern']for r in patterns)),rep=len(patterns),pairs=len(typ),untried=sum(t['untried']for t in typ),markers=len(rows),withMarkers=len({r['aid']for r in rows}),questions=sum(r['form']=='Вопрос'for r in rows))
Path('work/extra_stats.json').write_text(json.dumps(meta),'utf8')
