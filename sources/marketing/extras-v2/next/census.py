from pathlib import Path
import sys,collections,os,json,csv,urllib.parse as up,time,re,threading,concurrent.futures as cf,hashlib
sys.path.insert(0,'work')
import crawl
from crawl import domain,norm,make,get
base=Path('next')
db=Path('Stage_Marketing_Research/14_Database')
pr=db.parent/'16_Progress'
cache=base/'pages';cache.mkdir(exist_ok=True);crawl.cache=cache
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
A={s['aid']:s for s in read(db/'agencies.csv')}
q=read(pr/'Page_Queue.csv');v=read(db/'attempts.csv')
allowed=collections.defaultdict(set)
for x in read(db/'sites.csv'):allowed[x['sid']].update(domain(u)for u in [x['url'],x['final']]if u)
done={norm(t['requested'])for t in v}|{norm(t['url'])for t in v}
holds=set();ns=collections.Counter();buckets=collections.defaultdict(list);kinds=collections.Counter();screen=[]
for x in sorted(q,key=lambda r:len(r['url'])):
 u=x['url'];sid=x['sid'];k=x['kind'];url=norm(u);s=up.urlsplit(u);p=up.unquote(s.path).lower()
 item=make(sid,x,u,k);reason=''
 if url in done:reason='Повтор попытки или варианта URL'
 elif s.scheme not in ('http','https')or domain(u)not in allowed[sid] or s.username or s.port or crawl.skip.search(p) or re.search(r'delete|logout|remove|unsubscribe|opcache|/auth/|/apply|/career|/login|/register|/account|/api/|/signup|/signin|logout|/checkout|sign-up|/redirect|/\.',p):reason='Служебная ссылка или вне отбора'
 elif url in holds:reason='Повтор в очереди'
 elif ns[sid,k]>=20 and k in ('Услуги','Кейсы','Отрасли','Каталог','Продукты','Материалы') and not A[x['aid']]['country'].startswith(('Россия','Казахстан','Беларусь')) and not re.search('price|demo|roi|calculator|template|trial|how-it|cost|case-studies/?$|use-cases/?$|/tools|audit|quiz',p):reason='Дополнительный вариант в группе, где отобрано не менее 20 адресов'
 else:
  holds.add(url);ns[sid,k]+=1;kinds[k]+=1;buckets[sid].append(item)
 screen.append(dict(**x,pid=item['pid'],reason=reason))
def save():
 with (base/'screen.csv').open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=screen[0]);w.writeheader();w.writerows(screen)
def do(sid):
 items=sorted(buckets[sid],key=lambda t:(t['kind'] not in ['Калькулятор','Стоимость','Демонстрация','Диагностика','Гарантии'],len(t['requested'])))
 stop=0
 for item in items:
  if (cache/(item['pid']+'.json')).exists():continue
  try:d=crawl.fetch(item)
  except Exception as e:print(str(e)[:80]);continue
  if str(d.get('status')) in ('403','429','401','402') or re.search('HTTP Error (403|429|401|402)|captcha|проверка доступа',d.get('error',''),re.I):break
  stop=(stop+1 if d.get('error')else 0)
  if stop>=4:break
  time.sleep(0.65)
 return sid
if __name__=='__main__':
 save()
 print(len(q),sum(kinds.values()),len(buckets),ns.most_common(5),flush=True)
 with cf.ThreadPoolExecutor(26)as pool:
  tasks=[pool.submit(do,sid)for sid in sorted(buckets,key=lambda s:(-len(buckets[s]),s))]
  for j,task in enumerate(cf.as_completed(tasks)):
   if j%20==0:print(j,task.result(),len(list(cache.glob('*.json'))),flush=True)
 print('end',len(list(cache.glob('*.json'))),flush=True)
