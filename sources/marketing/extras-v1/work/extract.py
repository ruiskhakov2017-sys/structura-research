from crawl import *
from features import *
from functools import lru_cache
import multiprocessing as mp
analysis=Path('work/processed')
analysis.mkdir(exist_ok=True)
def process(p):
 d=get(p)
 if not d:return
 isbrowser=p.parent.name=='render'
 sid=d.get('sid',d.get('id'))
 pid=d.get('pid') or (d['id'] if d.get('deep') else sid+'-00')
 dest=analysis/(pid+('.v' if isbrowser else '.t')+'.json')
 if dest.exists() and dest.stat().st_mtime>max(p.stat().st_mtime,Path('work/features.py').stat().st_mtime,Path('work/extract.py').stat().st_mtime):return
 text=clean(d.get('text',''))
 url=d.get('url','')
 kind=d.get('kind') or 'Главная'
 title=d.get('title','')
 bad=d.get('error','').split('\n')[0]
 if len(text)>=130 and d.get('status')==200 and isbrowser:bad=''
 if re.search(r'^((?:403|404|502|503)\b|access denied|attention required|just a moment|страница не найдена|one moment|checking your browser|forbidden|robot check|page not found|сайт недоступен|verify you|error 404|404 not found|human verification|security check|domain for sale)',title,re.I) or re.search(r'domain is for sale|buy this domain|verify you are human|проверяем ваш браузер|enable javascript and cookies to continue|web server is down|verifying you are human|checking if the site connection is secure|this domain has been suspended',text[:350],re.I):bad='Заглушка или проверка доступа'
 if len(text)<115 and not bad:bad='Недостаточно текста'
 headings=[h['t'] for h in d.get('headings',[]) if h['t'] and not re.fullmatch(r'[\d\W]+',h['t'])]
 headings=list(dict.fromkeys(headings))
 h1=next((x['t'] for x in d.get('headings',[]) if x['tag']=='H1' and len(x['t'])>4),next(iter(headings),title))
 result=dict(pid=pid,sid=sid,aid=d['aid'],url=url,requested=d.get('requested',url),kind=kind,anchor=d.get('anchor',''),title=title[:145],status=d.get('status',''),error=bad,date='2026-12-12',length=len(text),mode='Браузер' if isbrowser else 'PDF' if d.get('mime') else 'HTML',sig=hashlib.sha1(text.encode()).hexdigest()[:16])
 if not bad:
  lead=clean(' '.join(d.get('hero',[])))
  snippetMap=snippets(text[:39000])
  widgets=Counter(w[0] for w in d.get('widgets',[]))
  links=[(t,u) for t,u,*_ in d.get('links',[]) if u and u.startswith('http') and t]
  forms=[[q[0],[' '.join(f).strip()[:48] for f in q[1] if f[0] not in ('submit','button','reset','hidden')]] for q in d.get('forms',[]) if q[1]]
  result.update(signals=snippetMap,h1=h1,headings=headings[:55],ctas=list(find_ctas(d))[:60],widgets=widgets,forms=forms,links=len(set(u for t,u in links if domain(u)==domain(url))),shots=d.get('shots',[]),mobile=d.get('mobile',[]),media=d.get('media',[]),hero=lead[:2500],hints=snippets(lead[:1800]) if lead else {},height=d.get('height',0))
 dest.write_text(json.dumps(result,ensure_ascii=False),'utf8')
if __name__=='__main__':
 files=list(cache.glob('*.json'))+list(Path('work/render').glob('*.json'))
 with mp.Pool(5) as pool:
  for i,r in enumerate(pool.imap_unordered(process,files,chunksize=15)):
   if i%500==0:print(i,flush=True)
 print(len(files))
