from crawl import *
seen=set();queue=[]
def add(sid,aid,u,kind):
 if norm(u) in seen:return
 seen.add(norm(u))
 item=make(sid,{'aid':aid},u,kind)
 if (Path('work/render')/(item['pid']+'.json')).exists():return
 queue.append(dict(id=item['pid'],aid=aid,sid=sid,url=u,deep=True,kind=kind))
def manual(u,kind):
 for sid,a,url in sites:
  if domain(url)==domain(u) or domain(get(Path('work/render')/(sid+'.json')).get('url',''))==domain(u):
   if norm(url)!=norm(u):add(sid,a['aid'],u,kind)
   return
 print('?',u)
for p in db.glob('expert*.jsonl'):
 for line in p.read_text('utf-8-sig').splitlines():
  if line.strip():
   d=json.loads(line);manual(d['url'],d['category'])
for u in ['https://dev-bot.su/products','https://aisol.kz/tools/roi-calculator-widget.html','https://aisol.kz/tools/tz-builder-widget.html','https://aisol.kz/tools/checklist-widget.html','https://aisol.kz/resource-vendor-questions','https://ailean.ru/pricing','https://azamat.ai/ru/','https://jsglobal.by/ai-audit/']: manual(u,'Разбор')
kinds=['Калькулятор','Диагностика','Стоимость','Каталог','Демонстрация','Процесс','Гарантии','Услуги','Кейсы','Отрасли','Продукты','Контакты','Команда','Об агентстве','Отзывы','Вопросы','Материалы']
for sid,a,url in sites:
 home=get(Path('work/render')/(sid+'.json'))
 txt=get(cache/(sid+'-00.json'))
 if not home.get('shots') and home.get('status') not in [401,403,429] and home.get('error'):
  queue.append(dict(id=sid,aid=a['aid'],url=url,force=True))
 b=candidates([home,txt],home.get('url') or txt.get('url') or url,url)
 for t in kinds:
  if t not in b:continue
  options=sorted(b[t].values(),key=lambda z:(z[0].count('/'),len(z[0])))
  u=options[0][0]
  if u.lower().endswith('.pdf'):continue
  if t in kinds[:5] or (len([q for q in queue if q.get('sid')==sid])<1 and t in kinds[:12]):add(sid,a['aid'],u,t)
print(len(queue),collections.Counter(x.get('kind') for x in queue))
Path('work/'+sys.argv[1]+'.json').write_text(json.dumps(queue,ensure_ascii=False),'utf8')
