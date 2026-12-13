from pathlib import Path
import json,csv,collections,re,sys
def get(path):
 try:return json.loads(Path(path).read_text('utf8'))
 except:return {}
def clean(t):return ' '.join(t.split())
def norm(t):return re.sub(r'\W','',t.casefold())
if len(sys.argv)>1:
 d=get('next/menu.json')
 for i in range(int(sys.argv[1]),int(sys.argv[2])+1):
  r=d[i-1]
  print(i,r['name'][:13], ' / '.join(v['t'][:int(sys.argv[3])] for v in r['v'][:int(sys.argv[4])]))
 quit()
a=get('next/uncovered.json');p=get('work/pack.json');q=get('work/combined.json')['pages'];b=collections.defaultdict(list)
for r in p['researched_pages']:b[r['aid']].append(r)
def read(f):return list(csv.DictReader(Path('Stage_Marketing_Research/14_Database/'+f+'.csv').open(encoding='utf-8-sig')))
price={r['aid']:r for r in read('price_review')if r['status']=='Ценовой ориентир'}
lang=collections.defaultdict(list)
for t in read('pain_language'):lang[t['aid']].append(t)
for r in a:
 k=r['aid'];c=[];used=set()
 def add(pid,t,kind=''):
  t=clean(t).replace('|','·')
  if len(t)<7 or norm(t)[:40]in used:return
  used.add(norm(t)[:40]);c.append(dict(pid=pid,t=t[:360],kind=kind))
 if k in price:add(price[k]['pid'],price[k]['fragment'],'price')
 arr=b[k]
 main=next((x for x in arr if x['kind']=='Главная'),arr[0])
 pid=main['pid'];f=q[pid]
 t=f['h1'];hero=f.get('hero')or''
 h=' '.join(s for s in f['headings'][:6]if len(s)>7)
 if len(t)>5: hero=hero[hero.lower().find(t.lower()):]if t.lower() in hero.lower()else t+' '+h
 if len(hero)<26:hero=h
 add(pid,hero,'hero')
 for s in lang[k]:add(s['pid'],s['original'],'pain')
 for page in sorted(arr,key=lambda x:(x['kind'] not in ['Калькулятор','Стоимость','Демонстрация','Диагностика','Гарантии'],not x['nShots'],x['kind'] not in ['Каталог','Кейсы'])):
  f=q[page['pid']];add(page['pid'],' · '.join(f['headings'][:8])or f['title'],'headings')
 if not c:print('empty',k,main)
 r.update(v=c,name=r['agency'])
Path('next/menu.json').write_text(json.dumps(a,ensure_ascii=False),'utf8')
