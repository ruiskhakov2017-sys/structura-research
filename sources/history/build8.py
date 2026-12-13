import os,csv,json,zipfile,collections,io,sys,hashlib,re
from pathlib import Path
src=Path('C:/Users/ruisk/Downloads')
out=Path('STRUCTURA_Концепция')
cache=Path('_structura_review')
d=json.loads(Path('STRUCTURA_Решение/Каталог.json').read_text(encoding="utf-8"))
i=d['inds']
rows=d['rows']
def load(x):return json.loads((cache/(str(x)+'.json')).read_text(encoding='utf-8-sig'))

out.mkdir(exist_ok=True)
def txt8(x):return (cache/x).read_text(encoding="utf-8-sig")
sector={}
ex={int(k):v for k,*v in (s.split('|')for s in txt8("texts8.txt").strip().splitlines())}
for n,ar in i.items():
 q=ar["updated"];l=[s for s,t in q]+[r['j']for r in rows if r['grade'][n]=='2'and r['v']!='Регламент']
 sector[n]=dict(n=ar["name"],ids=l,q=q,group=ar['group'],words=ar['words'])
db={}
for r in rows:
 j=r['j']
 if any(j in sec['ids'] for sec in sector.values()):
  x=dict(name=r['name'],topic=r['topic'],needed=r['inputs'],buyer=r['buyer'],desc='Проверим на ваших данных, как устроена эта операция. Ожидаемый результат — '+r['result'].strip().rstrip('.')+'.')
  if j in ex:x.update(dict(zip(('label','desc','unit'),ex[j])))
  db[j]=x
assert all(j in db and j in ex for ar in sector.values() for j,t in ar['q'])
print('services',len(db),'placements',sum(len(ar['ids'])for ar in sector.values()))
allhtml='\n'.join(txt8(k+'.txt')for k in ('shell8','js8a','js8b'))
(out/'Структура.html').write_text(allhtml.replace('@@JSON@@',json.dumps([sector,db],ensure_ascii=False).replace('</','<\\/')),encoding="utf-8")