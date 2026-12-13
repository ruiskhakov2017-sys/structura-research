from crawl import *
seen=set();by=collections.defaultdict(list);shots=collections.Counter()
for p in Path('work/render').glob('*.json'):
 d=get(p)
 if d.get('shots'):seen.add(norm(d['url']));shots[d['aid']]+=1
for p in cache.glob('*.json'):
 d=get(p)
 if not d or d.get('error') or d.get('mime') or d.get('kind')=='Главная' or norm(d.get('url','')) in seen or len(d.get('text',''))<400:continue
 if (Path('work/render')/(d['pid']+'.json')).exists():continue
 t=d['kind'];low=d.get('title','')+' '+d['url']
 score=0
 if re.search('калькул|calculat|rechner|kalkula|квиз|quiz|precios|pricing|prijzen|tarif|prices?|/roi|/plans|/demo|use-cases/?$|/solutions/?$|/tools/?$|диагностик|/стоимость|assess|/kosten|hinnat|/priser|/audit|/katalog|/каталог',low,re.I):score+=9
 if any(w[0] in ['range','number','radio'] for w in d.get('widgets',[])):score+=7
 if re.search('стои[тм]|кейс|case stud|success stor|industry|industries|отрасл|отзыв|testimoni|industries|пилот|гарант|contact|kontakt|контакт|/process|клиенты',low,re.I):score+=3
 if re.search('blog|insights|news|article|/tag/',low,re.I):score-=4
 if t in ['Отрасли','Кейсы','Контакты','Услуги','Каталог','Процесс','Снижение риска','Отзывы']:score+=1
 if len(d.get('headings',[]))>4:score+=1
 by[d['sid']].append((score,d))
jobs=[]
for sid,a,url in sites:
 used=set();count=0
 for score,d in sorted(by[sid],key=lambda z:-z[0]):
  if d['kind'] in used or norm(d['url']) in seen:continue
  if count>=max(1,3-shots[a['aid']]) and (score<8 or count>=3):continue
  used.add(d['kind']);count+=1;seen.add(norm(d['url']))
  jobs.append(dict(id=d['pid'],aid=a['aid'],sid=sid,url=d['url'],deep=True,kind=d['kind']))
print(len(jobs),collections.Counter(x['kind'] for x in jobs))
Path('work/moreviews.json').write_text(json.dumps(jobs,ensure_ascii=False),'utf8')
