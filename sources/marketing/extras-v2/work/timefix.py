from crawl import *
from features import rules,snippet
tag='Потери времени';regex=rules[tag];n=0
for f in Path('work/processed').glob('*.json'):
 d=get(f)
 if not d.get('signals')or (not tag in d['signals']and not tag in d.get('hints',{})):continue
 b=f.name.endswith('.v.json');file=(d['sid']if b and d['pid'].endswith('-00')else d['pid'])+'.json'
 data=get((Path('work/render') if b else cache)/file)
 assert data.get('text'),file
 target={'signals':clean(data['text'])[:39000],'hints':d['hero'][:1800]}
 for k,t in target.items():
  d[k].pop(tag,None);m=regex.search(t)
  if m:d[k][tag]=snippet(t,m)
 f.write_text(json.dumps(d,ensure_ascii=False),'utf8');n+=1
print(n)
