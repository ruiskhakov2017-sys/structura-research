from crawl import *
from PIL import Image,ImageStat
import math
shots=root/'13_Screenshots'
checks=get(Path('work/checks.json'))
for p in shots.glob('*.jpg'):
 if p.name in checks and p.stat().st_size==checks[p.name][0]:continue
 try:
  with Image.open(p) as im:
   im.draft('RGB',(140,85))
   thumb=im.convert('L').resize((160,100))
   st=ImageStat.Stat(thumb)
   checks[p.name]=[p.stat().st_size,round(st.stddev[0],2),round(thumb.entropy(),2),round(max(thumb.histogram())/16000,4),hashlib.md5(p.read_bytes()).hexdigest()]
 except:pass
Path('work/checks.json').write_text(json.dumps(checks))
bad=[k for k,v in checks.items() if v[1]<5 or v[3]>.985 or v[2]<.3]
print('Checked',len(checks),'excluded',len(bad),'heroes',sum(k.endswith('-hero.jpg') for k in bad))
retry=[]
for sid,a,u in sites:
 d=get(Path('work/render')/(sid+'.json'))
 if d.get('status') in [402,403,401,429]:continue
 if not d.get('shots') or sid+'-hero.jpg' in bad or not any('mobile' in s['file'] for s in d.get('shots',[])):
  retry.append(dict(id=sid,aid=a['aid'],url=u,force=True))
print('Retry',len(retry))
Path('work/retry.json').write_text(json.dumps(retry))
print('counts',len(list(cache.glob('*.json'))),len(list(Path('work/render').glob('*.json'))))
