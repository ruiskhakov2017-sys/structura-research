from pathlib import Path
import urllib.request as req, urllib.parse as up, urllib.error as err
import re, json, concurrent.futures as cf, time, threading, csv, hashlib, collections, sys, itertools
from lxml import html
from datetime import datetime
root=Path('Stage_Marketing_Research')
db=root/'14_Database'
pr=root/'16_Progress'
cache=Path('work/text')
cache.mkdir(exist_ok=True)
src=json.loads(Path('work/audit.json').read_text('utf8'))
sites=[(a['aid']+('b' if i else ''),a,u) for a in src for i,u in enumerate(a['urls'])]
def domain(u):return (up.urlsplit(u).hostname or '').lower().removeprefix('www.')
def norm(u):return up.unquote(u).split('#')[0].split('?')[0].rstrip('/').lower().replace('://www.', '://')
def clean(s):return ' '.join(s.split())
def get(p):
 try:return json.loads(p.read_text('utf8'))
 except:return {}
types=[
('Калькулятор',r'calculat|calcula|kalkul|rechner|рассчит|калькул|bereken|laskuri|beregner|calc-|/roi\b|simulat|kalkyl'),
('Диагностика',r'assess|quiz|diagnos|опрос|диагност|квиз|self-test|readiness|health.check|potenzial|quick.scan|checklist|check-list|аудит|audit|scans?\b|/test\b'),
('Стоимость',r'pricing|prices?|rates\b|priser|tarif|прайс|цен[ыа]|стоимост|paket|prijzen|prezzi|packages|precios|hinnasto|pakker|cennik|ceník|kosten|preise|kostnad|subscription|стоить|planes'),
('Демонстрация',r'(?:^|[ /-])(demo|démo|try|playground|interactive|демо|попроб|simul|sandbox|тестиров|examples|showcase|tour\b)'),
('Каталог',r'use.?case|solution.?library|catalog|сценари|каталог|библиотек|готовые решен|примеры|templates|vorlagen|biblioth|anwendungen|anwendungsf|toepassingen|application examples|marketplace|/library|/tools|workflows|plantillas|agents/$|/agents$|/solutions$|/agents\b'),
('Гарантии',r'garant|guarantee|гарант|refund|ownership|sicherheit|securit[yé]|safety|безопасност|sikkerhet'),
('Вопросы',r'/faq|questions|вопрос|häufig|gestelde vragen|fragen|pytania|preguntas'),
('Процесс',r'how.we|how.it|our.process|method|как мы|как работ|этап|aanpak|werkwijze|arbeitsweise|ablauf|/process/?$|/approach|vorgehen|m[eé]thod|samarbejde|vägen|współpraca'),
('Отзывы',r'reviews|testimoni|отзыв|рекомендац|avis.clients|bewertungen|kundestemmer|recensies|omdömen|referenzen'),
('Кейсы',r'case.stud|cases?\b|портфолио|кейсы?|проект[ыа]|stories|portfolio|projects?|réalisations|kunden|projekte|klant|kunder|reference|success|clients|referencje|referens|przykład|реализова|our.work'),
('Отрасли',r'sector|industr|branch|vertical|сфер|отрасл|отраслев|/niches|/bran|secteur|toimial|retail|manufactur|logistic|e.?commerce|healthcare|недвижимо|строитель|производств|/medizin|real.estate|medical|dental'),
('Команда',r'our.team|founder|/team|команд|основател|people\b|equipo|équipe|unsere.team|tiimi|zespół'),
('Об агентстве',r'about|о нас|о компании|/o-nas|/company/?$|over.ons|über.uns|ueber.uns|qui.sommes|propos|/om[-/]|/om$|chi.siamo|nosotros|/meista|meistä|/tietoa|agencia$|agence$|agentur$|/studio$'),
('Контакты',r'contact|kontakt|контакт|/book|start.a|обсуди|связаться|заявк|консультаци|записаться|/get.started|yhteys|yhteyttä|aanvragen|call\b|/meeting|/consultation'),
('Продукты',r'products?|продукт|platform|платформ|software|saas|systeme|integrations?|integrationer|испытать|solution[s]?/|решени|solutions?\b|lösungen|loesungen|oplossingen|soluzioni|løsninger|rozwiązania|ratkaisut|soluciones'),
('Услуги',r'servi|diensten|expertise|leistungen|услуги?|направления|angebot|tjänster|ydelser|tjenester|palvelut|oferta|usługi|služby|what.we.do|beratung|consulting|automation|automatis|automaty|автоматиз|ai-agent|ии-агент|chatbot|чат-бот|разработ|внедрен|agentic|voice.ai|chat.bot|/n8n|/ai\b|intelligence|интеграц|beratung|marketing'),
('Материалы',r'guides?|whitepaper|ebook|e-book|freebie|ресурс|чек.лист|ресурс|материал|academy|ressour|resources|handbook|download|/pdf|leitfaden|webinar|toolkit|open.source|обучени|инструкц'),
('Реквизиты',r'impressum|legal.notice|mentions.legales|реквизит|imprint|aviso.legal|условия.работы|договор|offerta|оферта')]
types=[(t,re.compile(p,re.I)) for t,p in types]
skip=re.compile(r'login|/auth\b|signup|/sign-|/admin|/cart|checkout|/shop/|unsubscribe|delete|logout|remove|cancel|/wp-|/cdn-|/privacy|/cookie|/terms|/agb|politika|privacy|персональн|vacanc|career|jobs|/karriere|/blog/|/news/|/artikel/|/insight[s]?/|/articles?/|/post/|/tag/|/author/|/category/|/wp-content/|\.(zip|mp4|mp3|jpg|webp|png|jpeg|svg|css|js|exe|docx?|xlsx?|xml|json|rar|ico|woff2?)$|/feed/',re.I)
def candidates(records,home,orig):
 buckets=collections.defaultdict(dict)
 for r in records:
  for link in r.get('links',[]):
   if len(link)<2:continue
   text,url=link[:2]
   try:
    url=up.urljoin(r['url'],url).split('#')[0].split('?')[0]
    a=up.urlsplit(url)
    if a.scheme not in ['http','https'] or a.port or a.username or domain(url) not in [domain(home),domain(orig)] or norm(url) in [norm(home),norm(orig)] or len(url)>350:continue
    path=up.unquote(a.path).lower().rstrip('/')
    if not path or re.fullmatch('/[a-z]{2}',path) or skip.search(path):continue
    for t,p in types:
     if p.search(path+' '+text[:85]):
      buckets[t].setdefault(norm(url),(url,text[:100]));break
   except: pass
 return buckets
def fetch(item):
 url=item['requested']
 p=cache/(item['pid']+'.json')
 if p.exists() and not item.get('retry'):return get(p)
 d={**item,'url':url,'date':datetime.now().isoformat(timespec='seconds')}
 try:
  r=req.urlopen(req.Request(up.quote(url,safe=':/?&=~+%#;@!$(),-*'),headers={'User-Agent':'STRUCTURA-Research/1.0 (public commercial page review)','Accept':'text/html,application/xhtml+xml,application/pdf'}),timeout=10)
  d.update(status=r.status,url=r.url)
  mime=r.headers.get_content_type()
  if mime=='application/pdf':
   from pypdf import PdfReader
   import io
   pdf=PdfReader(io.BytesIO(r.read(10000000)))
   d.update(text='\n'.join((pg.extract_text() or '')[:3500] for pg in pdf.pages[:30]),title='PDF',pages=len(pdf.pages),mime=mime)
  elif 'html' not in mime: d['error']='Формат '+mime
  else:
   data=r.read(4800000)
   enc=r.headers.get_content_charset() or ('windows-1251' if re.search(b'charset=.?(?:windows-1251|cp1251)',data[:800],re.I) else 'utf8')
   doc=html.fromstring(data.decode(enc,errors='replace'))
   for e in doc.xpath('//script|//style|//noscript|//svg|//template|//head/link|//*[@hidden]'):e.drop_tree()
   body=doc.find('body')
   if body is None:body=doc
   txt=lambda e:clean(e.text_content())
   d['title']=clean(doc.findtext('.//title') or '')[:280]
   d['text']='\n'.join(clean(t) for t in body.itertext() if clean(t))[:85000]
   d['links']=[[txt(e)[:110],up.urljoin(r.url,e.get('href'))] for e in body.xpath('.//a[@href]')[:600]]
   d['headings']=[dict(t=txt(e)[:180],tag=e.tag.upper()) for e in body.xpath('.//h1|.//h2|.//h3|.//h4|.//summary') if txt(e)][:150]
   d['forms']=[[i,[[e.get('type') or e.tag,e.get('placeholder') or e.get('name') or ''] for e in f.xpath('.//input[not(@type="hidden")]|.//textarea|.//select')]] for i,f in enumerate(body.xpath('.//form'))]
   d['widgets']=[[e.get('type') or e.tag,0,e.get('name') or ''] for e in body.xpath('.//input[@type="range" or @type="number" or @type="radio"]|.//select|.//video|.//details|.//iframe')][:100]
   d['buttons']=[txt(e)[:90] for e in body.xpath('.//button') if txt(e)][:80]
   if len(d['text'])<100:d['error']='Мало текста, нужен JS'
   elif re.search('captcha|just a moment|checking your browser|access denied|attention required|403 forbidden|проверка браузера|domain (?:is )?for sale|security verification|verifying you are human|robot check|page not found|^404',d['title'],re.I):d['error']='Проверка доступа или заглушка'
 except err.HTTPError as ex:d.update(status=ex.code,error=str(ex))
 except Exception as ex:d['error']=str(ex)[:220]
 p.write_text(json.dumps(d,ensure_ascii=False),'utf8')
 return d
def make(sid,a,u,kind):
 return dict(sid=sid,aid=a['aid'],pid=sid+('-00' if kind=='Главная' else '-'+hashlib.sha1(norm(u).encode()).hexdigest()[:9]),requested=u,kind=kind)
def progress():
 rows=[]
 for sid,a,u in sites:
  d=get(cache/(sid+'-00.json'));v=get(Path('work/render')/(sid+'.json'))
  state='Браузер' if v.get('shots') else 'HTML' if d.get('text') and not d.get('error') else 'Ошибка' if d else 'В очереди'
  rows.append(dict(sid=sid,agency=a['agency'],url=u,state=state,reason=d.get('error',''),pages=len(list(cache.glob(sid+'-*.json')))))
 for name,part in [('Completed',[r for r in rows if r['state'] in ['HTML','Браузер']]),('Remaining',[r for r in rows if r['state']=='В очереди']),('Failed',[r for r in rows if r['state']=='Ошибка'])]:
  with (pr/(name+'_Agencies.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(part)
 count=collections.Counter(r['state'] for r in rows)
 log=f"{datetime.now():%H:%M:%S} — {dict(count)}. Запросов к страницам {sum(r['pages'] for r in rows)}. Снимков {len(list((root/'13_Screenshots').glob('*.jpg')))}."
 print(log,flush=True)
 with (pr/'Research_Log.md').open('a',encoding='utf8') as f:f.write(log+'\n\n')
 for n in ('Research_Progress','Coverage_Report'):(pr/(n+'.md')).write_text('# Идёт сбор материалов\n\n'+log+'\n\nСтатус означает доступ к главной. Анализ внутренних страниц продолжается.','utf8')
def deep(args,second=False):
 sid,a,u=args
 home=get(cache/(sid+'-00.json'));v=get(Path('work/render')/(sid+'.json'))
 if home.get('status') in (401,403,429) and not v.get('shots'):return
 base=v.get('url') or home.get('url') or u
 records=[home,v]
 if second:records.extend(get(p) for p in cache.glob(sid+'-*.json') if not p.name.endswith('-00.json'))
 buckets=candidates(records,base,u)
 seen={norm(r.get('requested','')) for r in records}
 selected=[]
 for t,b in buckets.items():
  ordered=sorted(b.items(),key=lambda z:(z[0].count('/'),len(z[0])))
  limit=(3 if t in ['Услуги','Каталог','Продукты','Кейсы','Отрасли','Калькулятор','Стоимость','Демонстрация','Диагностика'] else 1)
  if second:limit+=int(limit>1)
  for key,(url,anchor) in ordered[:limit]:
   if key in seen:continue
   seen.add(key);selected.append({**make(sid,a,url,t),'anchor':anchor})
 data={'discovered':{k:[u[0] for u in v.values()] for k,v in buckets.items()}}
 Path('work/routes/'+sid+'.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
 for item in selected:
  r=fetch(item)
  if r.get('status')==429:break
  time.sleep(0.5)
if __name__=='__main__':
 Path('work/routes').mkdir(exist_ok=True)
 (pr/'Continue_Research.md').write_text('Сбор с возобновлением по ID. Из корня проекта запустить work/crawl.py и node work/visual.cjs. Первичные результаты в work/text и work/render. Файлы с готовыми ID пропускаются.','utf8')
 with cf.ThreadPoolExecutor(24) as pool:
  for i,t in enumerate(cf.as_completed([pool.submit(fetch,make(sid,a,u,'Главная')) for sid,a,u in sites]),1):
   t.result()
   if i%20==0 or i==len(sites):progress()
  for second in [False,True]:
   for i,t in enumerate(cf.as_completed([pool.submit(deep,s,second) for s in sites]),1):
    try:t.result()
    except Exception as e:print(e)
    if i%20==0 or i==len(sites):progress()
  retry=[get(p) for p in cache.glob('*.json') if p.stat().st_size<1300]
  retry=[{**r,'retry':True} for r in retry if r.get('error') and r.get('status') not in [401,403,404,410,429,200]]
  for t in cf.as_completed([pool.submit(fetch,x) for x in retry]):t.result()
  progress()
