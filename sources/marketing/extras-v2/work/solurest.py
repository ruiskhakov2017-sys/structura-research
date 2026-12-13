from crawl import *
seen={norm(t['requested'])for t in csv.DictReader((db/'attempts.csv').open(encoding='utf-8-sig'))}
for r in csv.DictReader((pr/'Page_Queue.csv').open(encoding='utf-8-sig')):
 u=r['url']
 if r['sid']!='W2-22-14' or domain(u)!='soluvide.com' or norm(u) in seen or skip.search(u) or re.search('logout|remove|unsubscribe|/auth/|/apply|/career|/login|/register|/account|/api/|/signup|/signin|/checkout|sign-up|/redirect|/\.',u):continue
 seen.add(norm(u));res=fetch(make(r['sid'],r,u,r['kind']))
 if res.get('status') in (429,403,401,402):break
 time.sleep(.65)