from crawl import *
jobs=collections.defaultdict(list)
priorities=['Калькулятор','Диагностика','Стоимость','Гарантии','Демонстрация','Процесс','Вопросы','Каталог','Отзывы','Команда','Контакты','Об агентстве','Отрасли','Кейсы','Услуги','Продукты','Материалы','Реквизиты']
for sid,a,orig in sites:
 existing=set(p.stem for p in cache.glob(sid+'-*.json'))
 d=get(Path('work/routes/'+sid+'.json')).get('discovered',{})
 for t in priorities:
  choices=sorted(d.get(t,[]),key=lambda u:(u.count('/'),len(u)))
  groups=set()
  for u in choices:
   x=make(sid,a,u,t)
   parts=up.urlparse(u).path.strip('/').split('/')
   shape='/'.join(parts[:-1])+'/*' if len(parts)>1 else parts[0]
   if x['pid'] in existing:groups.add(shape);continue
   if re.search(r'/(?:fr|en|de|es|ru|pt|pl|nl|it|ua|sv|no|dk|fi|da|ar|uk|cz|cs)/',up.urlparse(u).path) and len(choices)>4:continue
   if shape in groups and t not in priorities[:5]:continue
   if any(z['kind']==t for z in jobs[sid]) and t not in priorities[:5]:break
   if sum(z['kind']==t for z in jobs[sid])>=3:break
   if len(jobs[sid])>=9:break
   jobs[sid].append(x);groups.add(shape)
print(sum(len(v) for v in jobs.values()),flush=True)
def more(items):
 for x in items:
  r=fetch(x)
  if r.get('status') in (429,403):break
  time.sleep(0.65)
with cf.ThreadPoolExecutor(14) as pool:
 for i,f in enumerate(cf.as_completed([pool.submit(more,x) for x in jobs.values() if x])):
  f.result()
  if i%20==0:print(i,len(list(cache.glob('*.json'))),flush=True)
