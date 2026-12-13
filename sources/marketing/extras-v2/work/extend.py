from crawl import *
queue=[]; seen=set()
map_by_domain={domain(u):(sid,a,u) for sid,a,u in sites}
for sid,a,u in sites:
 v=get(Path('work/render')/(sid+'.json'))
 if v.get('shots'):map_by_domain[domain(v['url'])]=(sid,a,u)
def add(sid,a,u,kind,force=False):
 item=make(sid,a,u,kind)
 if norm(u) in seen or ((Path('work/render')/(item['pid']+'.json')).exists() and not force):return
 seen.add(norm(u))
 queue.append(dict(id=item['pid'],aid=a['aid'],sid=sid,url=u,deep=True,kind=kind))
for p in db.glob('expert*.jsonl'):
 for line in p.read_text('utf-8-sig').splitlines():
  if not line.strip():continue
  d=json.loads(line)
  u=d['url'].split('#')[0]
  if domain(u) not in map_by_domain:print('?',u);continue
  sid,a,h=map_by_domain[domain(u)]
  if norm(u)!=norm(h) and norm(u)!=norm(get(Path('work/render')/(sid+'.json')).get('url','')):add(sid,a,u,d['category'])
old=get(Path('work/more1.json'))
for x in reversed(old):
 if not x.get('deep') or norm(x['url']) in seen:continue
 if (Path('work/render')/(x['id']+'.json')).exists():continue
 queue.append(x);seen.add(norm(x['url']))
print(len(queue));Path('work/extend.json').write_text(json.dumps(queue,ensure_ascii=False),'utf8')
