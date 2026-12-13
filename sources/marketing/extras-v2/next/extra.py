from census import *
if __name__=='__main__':
 disabled=set()
 for f in cache.glob('*.json'):
  t=get(f)
  if t and (str(t.get('status'))in ('403','429','401','402') or re.search('HTTP Error (403|429|401|402)|captcha|проверка доступа',t.get('error',''),re.I)):disabled.add(t['sid'])
 for s in list(buckets):
  if any(not (cache/(i['pid']+'.json')).exists()for i in buckets[s]):disabled.add(s)
 buckets.clear()
 for r in screen:
  s=r['sid']
  if r['reason'].startswith('Дополн') and s not in disabled and norm(r['url']) not in holds:
   holds.add(norm(r['url']));buckets[s].append(make(s,r,r['url'],r['kind']))
 print(len(buckets),sum(map(len,buckets.values())),flush=True)
 with cf.ThreadPoolExecutor(18)as pool:
  for i,s in enumerate(pool.map(do,sorted(buckets,key=lambda s:-len(buckets[s])))):
   print(i,s,len(list(cache.glob('*.json'))),flush=True)
