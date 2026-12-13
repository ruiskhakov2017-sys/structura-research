from pathlib import Path
import csv,re,json
base=Path('STRUCTURA_II');d=base/'work';db=base/'Stage_Marketing_Research/14_Database'
def patch(p,pairs):
 t=p.read_text('utf8')
 for before,after in pairs:
  if before in t:t=t.replace(before,after)
 p.write_text(t,'utf8')
patch(db/'expert_task.jsonl',[('неоднозначный остаток в десять штук','фрагмент о десяти штуках с неясной единицей продажи')])
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def readjson(f):return json.loads(Path(f).read_text('utf8'))
D=readjson('work/price.json');prev={r['aid']for r in D}
y={}
for r in read(db/'signals.csv'):
 if r['feature']=='Открытая цена' and r['aid']not in prev:y.setdefault(r['aid'],r)
approve=set('W2-03-08 W2-04-11 W2-07-09 W2-08-09 W2-09-04 W2-14-06 W2-14-11 W2-20-10'.split())
nums=[];updates=[]
for k,r in y.items():
 pid=r['pid'];f=' '.join(readjson(d/'text'/(pid+'.json'))['text'].split())
 simple=re.sub(r'\s+','',f).lower()
 quote=r['fragment'];match=re.search(r'\s*'.join(re.escape(c)for c in quote if not c.isspace()),f,re.I)
 if match:quote=match[0]
 if len(quote.split())>20:quote=' '.join(quote.split()[:20])
 if k in approve:nums.append(len(D)+1)
 D.append(dict(aid=k,agency=r['agency'],pid=pid,url=r['url'],text=quote,id='PR'+str(len(D)+1)))
 updates.append(k)
print('extra',nums,updates)
(d/'price.json').write_text(json.dumps(D,ensure_ascii=False),'utf8')
p=d/'additional.py';p.write_text(Path('work/additional.py').read_text('utf8'),'utf8')
patch(p,[('data=get(Path(',f'yes.update({nums})\ndata=get(Path('),('из 234 агентств с совпадением. Оставлено 163 ориентира',f'из {len(D)} агентств с совпадением в ценовой выборке. Отобрано {163+len(nums)} ориентиров'),('содержит 163 ориентира по стоимости и 71 спорное совпадение',f'содержит {163+len(nums)} ценовых ориентиров и ещё {len(D)-163-len(nums)} совпадений, исключённых при проверке')])
p=d/'prepare.py'
patch(p,[('knownURLs={norm(p','knownURLs={norm(p'),('  for u in urls:\n   routes.append','  for u in urls:\n   routes.append')])
p=d/'guide.py'
patch(p,[('VIS8 VIS7 CIS21 WORLD18 PLUS12 PLUS13 CIS24 CIS10 CIS37 WORLD43 PLUS15 PLUS16 PLUS17 WORLD30 CIS31 CIS32 CIS33 WORLD34 WORLD31 VIS16 WORLD22 WORLD21 CIS2 CIS5 WORLD33 VISB11 WORLD49 CIS26 WORLD46 WORLD47','VIS8 VIS7 CIS21 WORLD18 MORE278 MORE81 CIS24 CIS10 CIS37 WORLD43 TASK1 TASK2 TASK5 SOL1 CIS31 CIS32 CIS33 WORLD34 WORLD31 SOL3 WORLD22 WORLD21 CIS2 CIS5 WORLD33 VISB11 WORLD49 CIS26 WORLD46 WORLD47'),('CIS29 CIS1 WORLD46 CIS34 VIS21 CIS8 PLUS17 CIS9 CIS16 CIS26 WORLD35 WORLD33 CIS12 CIS25 WORLD49','CIS29 CIS1 WORLD46 CIS34 TASK6 CIS8 PLUS17 SOL2 SOL3 CIS26 WORLD35 WORLD33 CIS12 CIS25 WORLD49'),('CIS3 CIS4 WORLD26 WORLD27 WORLD28 WORLD30 PLUS1 PLUS2 PLUS3 PLUS5 PLUS7 PLUS8 PLUS9 PLUS10 CIS45','CIS3 CIS4 WORLD26 WORLD27 WORLD28 WORLD30 TASK2 TASK3 TASK4 PLUS5 PLUS7 PLUS8 PLUS9 PLUS10 CIS45')])
p=d/'books.py'
patch(p,[("'+str(i)","'+str(i)")])