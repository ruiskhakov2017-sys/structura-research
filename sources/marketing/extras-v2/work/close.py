from evidence import *
import shutil
for art in Path('work/faq').glob('*.jpg'):
 target=root/'13_Screenshots'/art.name
 assert target.is_file();shutil.copyfile(art,target)
for f in Path('work/target').glob('*.json'):
 d=get(f);changed=False
 for shot in d.get('shots',[]):
  z=get(Path('work/faq')/(shot['key'].upper()+'.json'))
  if z:shot['pos']=z['y'];changed=True
 if changed:f.write_text(json.dumps(d,ensure_ascii=False),'utf8')
queue=list(csv.DictReader((pr/'Page_Queue.csv').open(encoding='utf-8-sig')))
v=list(csv.DictReader((db/'attempts.csv').open(encoding='utf-8-sig')))
done={(r['sid'],r['kind'])for r in v};used={norm(r['requested'])for r in v};bad={r['sid']for r in H if not r['pages']};jobs=[]
for r in sorted(queue,key=lambda r:len(r['url'])):
 u=r['url'];sid=r['sid'];k=r['kind']
 if (sid,k)in done or norm(u)in used or sid in bad or not re.match('^https?://',u) or re.search('logout|log-out|.pdf$|/admin|/login|unsubscribe',u,re.I):continue
 done.add((sid,k));used.add(norm(u))
 jobs.append(dict(id=make(sid,r,u,k)['pid'],aid=r['aid'],sid=sid,url=u,deep=True,kind=k))
print(len(jobs))
Path('work/closing.json').write_text(json.dumps(jobs,ensure_ascii=False),'utf8')
