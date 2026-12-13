from core import *
import requests,bs4,concurrent.futures,urllib.parse
def test(sr):
 sid=sr['source_id'];url=sr['url'];title='';code='';quote=''; matches=[]
 try:
  r=requests.get(url,timeout=(8,22),headers={'User-Agent':'Mozilla/5.0 (compatible; SMEresearch/1.0)'})
  code=str(r.status_code)
  if r.ok and 'html' in r.headers.get('content-type','').lower():
   soup=bs4.BeautifulSoup(r.content,'html.parser')
   title=' '.join(soup.title.stripped_strings)[:160] if soup.title else ''
   body=' '.join(soup.stripped_strings)
   def clean(x):return re.sub('[^а-яa-z0-9]','',x.lower().replace('ё','е'))
   b=clean(body)
   for m,a in ms.items():
    if sid!=refs(a)[0]:continue
    if a['quote']!='-':quote+=m+('+' if clean(a['quote']) in b else '?')+' '
    nums=re.findall(r'\b[1-9]\d+(?:[,.]\d+)?',a['impact'])
    if nums:matches.append(m+' '+','.join(n for n in nums if clean(n) in b))
 except Exception as ex:code=type(ex).__name__
 return dict(source_id=sid,http=code,observed_title=title,quote_check=quote or '—',found_numbers=' / '.join(matches))
old={x['source_id']:x for x in csv.DictReader(open(w/'check.csv',encoding='utf-8-sig'))} if (w/'check.csv').exists() else {}
with concurrent.futures.ThreadPoolExecutor(5) as pool:
 for x in pool.map(test,[x for s,x in src.items() if s not in old or old[s]['http']!='200']):old[x['source_id']]=x
csvout(w/'check.csv',list(old.values()))
print(Counter(x['http'] for x in old.values()))


