from crawl import *
from extract import process
from shutil import copyfile
s='W2-22-14';p=cache/(s+'-00.json');h=Path('work/render')/(s+'.json')
if 'deep'not in sys.argv:
 copyfile(Path('work/followup')/p.name,p)
 Path('work/solu.json').write_text(json.dumps([dict(id=s,aid=s,url='https://soluvide.com/',force=True)]))
elif 'end'in sys.argv:
 for x in [p,h]:process(x)
 for x in Path('work/render').glob(s+'-*.json'):process(x)
else:
 arg=next(i for i in sites if i[0]==s)
 for b in (False,True):deep(arg,b)
 rows=[]
 for x in cache.glob(s+'-*.json'):
  t=get(x)
  if x==p or t.get('error'):continue
  rows.append(dict(id=t['pid'],aid=s,sid=s,url=t['url'],kind=t['kind'],deep=True))
 Path('work/solunext.json').write_text(json.dumps(rows,ensure_ascii=False),'utf8')