import crawl as c, csv
log=c.pr/'Retry.csv'
rows=[]
c.cache=c.Path('work/followup')
c.cache.mkdir(exist_ok=True)
def retry(r):
 i=c.make(r['sid'],r,r['url'],'Главная')
 t=c.fetch(i)
 return dict(sid=r['sid'],url=i['requested'],date='2026-12-12',before=r['failure'],status=t.get('status',''),error=t.get('error',''),size=len(t.get('text','')))
with c.cf.ThreadPoolExecutor(5)as pool:
 rows=list(pool.map(retry,csv.DictReader((c.pr/'Failed_Agencies.csv').open(encoding='utf-8-sig'))))
with log.open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print([(r['sid'],r['status'],r['size'],r['error'][:24])for r in rows])