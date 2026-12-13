from pathlib import Path
import json,re,sys,collections
def g(p):return json.loads(Path(p).read_text('utf8'))if Path(p).exists()else {}
def norm(s):return re.sub(r'\W','',s.casefold().replace('ё','е'))
a=g('next/menu.json');p=g('work/combined.json')['pages'];dst=Path('STRUCTURA_II/work')
rst=[];jobs=[];sh=0;bad=[]
for file in sorted(Path('next').glob('notes*.txt')):
 for l in file.read_text('utf8').strip().splitlines():
  if not l:continue
  num,cod,rec=l.split(' ',2);i=int(num);m=int(cod[:-1]);j=ord(cod[-1])-97
  title,pain,apply=rec.split('|');ag=a[i-1];v=ag['v'][j];pid=v['pid'];f=p[pid];sid=f['sid'];aid=f['aid'];assert ag['aid']==aid
  lines=[(r['file'],norm(r.get('lines','')))for r in f['shots']if 'mobile'not in r['file']]
  docs=[g('work/text/'+pid+'.json'),g('work/render/'+(sid if pid.endswith('-00')else pid)+'.json')]
  texts=[norm(t.get('text',''))for t in docs if t.get('text')]
  options=[];words=v['t'].split()
  for a1 in range(min(len(words),14)):
   for n in range(min(len(words)-a1,10),0,-1):
    q=' '.join(words[a1:a1+n]).strip(' •.—+-:/,;→·|');k=norm(q)
    if len(k)<5 or not any(k in t for t in texts):continue
    scr=next((f for f,b in lines if k in b),'')
    score=min(len(k),50)/10+n-a1*.36+4*bool(scr)
    if v['kind']=='price':score+=6*bool(re.search(r'\d',q))
    options.append((score,q,scr));break
  if not options:bad.append([i,aid,pid,v['t'][:50]]);continue
  _,q,scr=max(options);sh+=bool(scr)
  k='more'+num
  if not scr:jobs.append([f['url'],[dict(key=k,quote=q,title=title)]])
  rst.append(dict(i=i,aid=aid,pid=pid,url=f['url'],agency=ag['agency'],title=title,quote=q,pain=pain,adapt=apply,m=m,filename=scr,kind=v['kind']))
print('total',len(rst),'screen',sh,'unmatched',bad)
Path('next/chosen.json').write_text(json.dumps(rst,ensure_ascii=False),'utf8')
Path('STRUCTURA_II/work/capture.json').write_text(json.dumps(jobs,ensure_ascii=False),'utf8')
code=Path('work/target.cjs').read_text('utf8')
code=code.replace('const queue=[...readings];',"const queue=JSON.parse(fs.readFileSync('work/capture.json'));").replace('worker(),worker()','worker(),worker(),worker(),worker()')
(dst/'more.cjs').write_text(code,'utf8')
