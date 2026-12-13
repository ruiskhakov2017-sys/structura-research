from crawl import *
import os,shutil,multiprocessing as mp
out=Path('work/render');out.mkdir(exist_ok=True)
def sync():
 for f in Path('../next/pages').glob('*.json'):
  if (cache/f.name).exists():continue
  if get(f):shutil.copyfile(f,cache/f.name)
def select():
 rows=collections.defaultdict(list);tasks=[]
 for file in Path('../next/pages').glob('*.json'):
  t=get(file)
  if not t or t.get('error') or t.get('mime') or not t.get('text') or (out/file.name).exists():continue
  s=t['sid'];k=t['kind'];u=t['url']
  score=4*(k in ('Демонстрация','Стоимость','Гарантии','Диагностика','Калькулятор','Каталог'))+4*int(bool(re.search('price|demo|roi|calculator|template|trial|how-it|cost|case-studies/?$|use-cases/?$|/tools|audit|quiz',u,re.I)))+2*(len(t.get('headings',[]))>4)+3*int(any(h[0]in ['range','radio','number']for h in t.get('widgets',[])))
  rows[s].append((score,t))
 used=set()
 for sid,arr in rows.items():
  focus=next(a['country'].startswith(('Россия','Казахстан','Беларусь'))for s,a,u in sites if sid==s)
  y=set()
  for score,x in sorted(arr,key=lambda e:(-e[0],len(e[1]['url']))):
   k=x['kind']
   if k in y or norm(x['url']) in used:continue
   if len(y)>=(5 if focus else 2)and score<8:continue
   y.add(k);used.add(norm(x['url']))
   tasks.append(dict(id=x['pid'],sid=sid,aid=x['aid'],url=x['url'],kind=k,deep=True))
 tasks=sorted(tasks,key=lambda x:(x['kind'],x['sid']))
 print(len(tasks));Path('work/jobs_remainingtypes.json').write_text(json.dumps(tasks,ensure_ascii=False),'utf8')
def pro():
 from extract import process
 jobs=[x for x in cache.glob('*.json') if not (Path('work/processed')/(x.stem+'.t.json')).exists()]
 jobs.extend(x for x in out.glob('*.json') if not (Path('work/processed')/((x.stem if get(x).get('deep') else x.stem+'-00')+'.v.json')).exists())
 print('To index',len(jobs),flush=True)
 with mp.Pool(5)as pool:
  for i,r in enumerate(pool.imap_unordered(process,jobs,chunksize=15)):
   if i%500==0:print(i,flush=True)
if __name__=='__main__':
 sync()
 if 'screen'in sys.argv:select()
 if 'pro'in sys.argv:pro()
