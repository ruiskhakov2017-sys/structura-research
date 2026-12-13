from crawl import *
from features import *
from collections import Counter,defaultdict
import sqlite3,os,math
from pathlib import Path
art=root/'02_Визуальная_библиотека'
sh=root/'13_Screenshots'
def dump(path,rows,keys=None):
 if not keys:keys=list(dict.fromkeys(k for r in rows for k in r))
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader()
  for row in rows:
   w.writerow({k:(json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else "'"+v if isinstance(v,str) and v.startswith(('=','@','+','-')) else v) for k,v in row.items()})
def readlines(p):return [json.loads(l) for l in p.read_text('utf-8-sig').splitlines() if l.strip()]
def write(p,t):p.write_text(t.strip()+'\n','utf8')
def jsave(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False),'utf8')
def short(t):return trim(t,9)
def join(seq,n=6):return ' · '.join(list(dict.fromkeys(str(s) for s in seq if s))[:n])
def sel(seq,keys):return [{k:r.get(k,'') for k in keys.split()} for r in seq]
byid={a['aid']:a for a in src}
aidof={sid:a['aid'] for sid,a,u in sites};homeurl={sid:u for sid,a,u in sites}
D=get(Path('work/combined.json'));P=D['pages'];experts=D['experts'];attempts=D['attempts']
ps=defaultdict(list);errors=defaultdict(list);homes={};m=defaultdict(list)
for p in P.values():
 ps[p['sid']].append(p)
 if p['kind']=='Главная':homes[p['sid']]=p
for a in attempts:
 if a['error']:errors[a['sid']].append(a)
lookup={}
for i,line in enumerate(Path('work/taxonomy.txt').read_text('utf8').splitlines(),1):
 t,need,motive,stage,action,place,ids=line.split('|')
 for code in ids.split():lookup[code]=(f'M{i:02}',t,need,motive,stage,action,place)
lookup['WORLD7']=lookup['CIS13']
tests={'Заявка':'Доля отправленных обращений среди начавших заполнение и доля подходящих запросов.','Выбор':'Сколько посетителей выбрали подходящий сценарий с первой попытки.','Согласование':'Доля предложений, после которых согласован следующий этап, и число уточнений по объёму.','Поиск':'Время до нужной карточки и доля тупиков поиска.','Оценка':'Доля посетителей, правильно назвавших задачу сотрудника после внедрения.','Проверка':'Доля участников, сумевших повторить проверку на другом примере.','Сравнение':'Сколько участников верно назвали состав и ограничение предложения.','Самодиагностика':'Доля начавших, которые выбрали первый процесс и дошли до конкретного примера.','Расчёт':'Доля завершивших расчёт и правильно объяснивших получившуюся сумму.','Узнавание':'Переходы к сценарию из блока проблемы и качество последующих заявок.'}
def match(s,pat):return bool(re.search(pat,s,re.I))
def subject(r):
 s=(r['pain']+' '+r['description']+' '+r['title']).lower()
 for k,pat in [('Риски и контроль','доступ|конфиденц|передач[аи] (?:код|исходник)|человек|безопас|исключен|сбо|гаранти|приёмк|ошиб|поддержк|зависимост'),('Стоимость и окупаемость','руб|стоим|[₽$€]|плат[ёеи]|цен[ауые]|бюджет|выручк|окупаем|смет[ауые]|затрат|возврат|платит|потер[ия] денег'),('Время и нагрузка','час|минут|нагрузк|врем[яе]|вручную|перепечат|очеред|вечер|задержк'),('Сбыт и заявки','заявок|заявк|заказ|продаж|лид[аыуо]|звон|клиенту ответ'),('Выбор решения','найти|отрасл|каталог|ориентир|сравн|перечень|фильтр|выбор')]:
  if match(s,pat):return k
 return 'Неопределённость результата'
def industry(s):
 for k,pat in [('Производство','производств|станк|завод|цех'),('Логистика','транспорт|доставк|логист|перевоз|груз'),('Услуги и запись','запис[ьи] на|салон|бронир|клиник|стомат'),('Строительство','стройк|строитель|подрядные работы'),('Торговля','товар|склад|прайс|артикул|закупк|цена продаж|заказ покупател'),('Профессиональные услуги','юрист|маркетинг|стать[ия]|копирайт|редактор|бухгалтер')]:
  if match(s,pat):return k
 return 'Несколько отраслей'
def audience(s):
 for k,pat in [('Руководитель продаж','продаж|звон|лидов|заявк|CRM|менеджер'),('Финансовый руководитель','плат[аёе]|смет|выруч|окупае|экономи|ставк|расход|бюджет'),('Руководитель операций','сверк|ввод|отчёт|работник|нагрузк|процесс|документ'),('Владелец и ответственный за ИТ','доступ|код|данны|прототип|гарант|систем|правила')]:
  if match(s,pat):return k
 return 'Владелец малого бизнеса'
freq=defaultdict(set)
for r in experts:freq[lookup[r['id']][0]].add(P[r['pid']]['aid'])
F=[]
caseids={'WORLD8','CIS43','VIS14','VIS18','UX34'}
rareids=set('TASK1 TASK2 TASK5 SOL1 SOL3 MORE278 MORE81 MORE131 MORE236 MORE183 MORE182 MORE50 CIS21 CIS24 CIS32 CIS34 CIS7 VISB3 WORLD43 WORLD50 WORLD18 VIS20 WORLD30 WORLD53 WORLD33 WORLD55 CIS37 PLUS18 PLUS17 PLUS15'.split())
high=set('SOL1 TASK1 TASK2 WORLD43 CIS37 CIS24 VIS20 WORLD46 CIS49 VISB12 PLUS15 PLUS16 PLUS17 PLUS18'.split())
for r in experts:
 code=r['id'];p=P[r['pid']];a=byid[p['aid']];sid=p['sid'];cat=r['category'];s=r['title']+' '+r['description'];issue=cat=='Недостаток'
 mid,t,need,motive,stage,action,place=lookup[code];case=code in caseids;tech=cat in ['Интерактив','Калькулятор','Квиз','Демонстрация','Форма'] or code in high or match(s,'ползунок|фильтр|калькулятор|игра|кнопок|демо.стенд')
 proof=bool(r['filename']);rare=code in rareids;diff='Высокая' if code in high else 'Средняя' if tech or cat in ['Каталог','До и после'] else 'Низкая'
 now=code not in {'CIS7','VIS20','WORLD46','VISB12','VIS2','PLUS18'} and not case
 number=bool(re.search(r'\d|рубл|порог|процент|минут|час|стоимост',r['description']))
 task=bool(re.search(r'заяв|сч[её]т|согласован|документ|звон|поставщи|заказ|ошиб|обработ|касс|случа|встреч|передач|шаг|контрол|провер|вручную|приёмк|сверк|отказ|правил|отч[её]т|ввод|продаж',s,re.I))
 testable=match(s,'пример|провер|сравн|демо|шаг|до и после|тест|сценари|прототип|интерактив|источни|пол[зя]|итог|критери|набор|расч[её]т|экран|формул')
 risk=cat in ['Снижение риска','Доверие','Возражения','Цена','До и после','Демонстрация'] or match(s,'поддержк|гаранти|услови|порог|инструкци|исключени|стоимост|провер')
 early=cat in ['Боли','Скрытый спрос','Время','Финансовые потери','Первый экран','Калькулятор','Квиз','До и после','Каталог']
 scale=cat in ['Каталог','Форма','Первый экран','Боли','Скрытый спрос','CTA','Калькулятор','Квиз','До и после']
 vals=[5+2*task+testable+proof-2*issue,4+2*number+task+testable+proof,4+3*early+2*task-issue,4+2*early+2*testable+proof-2*issue,4+number+2*testable+2*task-2*issue,4+3*risk+testable+proof-2*issue,4+2*risk+2*testable+proof-2*issue,4+3*early+task+proof-2*issue,5+2*risk+number+testable-2*issue,3 if case else 7+2*now,9 if rare else (7 if len(freq[mid])<5 else 5),{'Низкая':9,'Средняя':7,'Высокая':4}[diff],5+3*scale+int(not tech),5+2*now+task+testable-2*issue]
 score=round(sum(vals)/14,1)
 if issue:score=round((vals[11]+vals[1]+vals[7]+vals[5])/4,1)
 f=dict(r,aid=p['aid'],sid=sid,agency=a['agency'],website=homeurl[sid],date='2026-12-12',mechanic=t,mid=mid,need=need,motive=motive,stage=stage,action=action,place=(r['place'] or place).capitalize(),painType=subject(r),industry=industry(s),audience=audience(r['pain']+' '+s),score=score,rare=rare,noCases=not case,now=now,tech=tech,product=code in high,knownClients=False,difficulty=diff,spread=len(freq[mid]),scores=vals,objection=r['pain'],hypothesis='Сравнить страницу с предложенным блоком и без него. '+tests[stage],limit=r['weak'],shot=('../13_Screenshots/'+r['filename']) if proof else '',mediaReason='' if proof else 'Текст доступен, точно соответствующий кадр блока получить не удалось.',confidence='Высокая для наличия элемента' if proof else 'Текстовая проверка',result='Эффект на продажи не измерялся')
 if r['principle']==r['strong']:f['principle']=r['strong']+' Предполагаемый следующий шаг — '+action.lower()+'.'
 if code=='CIS22':f['weak']='Расчёт объединяет оценку рабочего времени с приростом оборота. Так нельзя определить дополнительную прибыль.'
 if code=='CIS7':f['weak']='Условие в 300 очков отодвигает обещанную таблицу для делового посетителя.'
 F.append(f);m[sid].append(f)
F.sort(key=lambda f:(f['category']=='Недостаток',not f['now'],not f['shot'],-f['score'],f['id']))
Fmap={r['id']:r for r in F}
shotids=defaultdict(list);J=defaultdict(list)
for r in F:
 J[r['pid']].append(r['id'])
 if r['filename']:shotids[r['filename']].append(r['id'])
shots=[];shotmap={};srows=[];bads=[];divert=[];allpages=[];matrix=[];ctas=[];forms=[];heroes=[];routes=[];found=[];badlinks=[];structures=[]
known=set()
for sid,a,url in sites:
 aid=a['aid'];name=a['agency'];arr=ps[sid];h=homes.get(sid,{});visual=any(p['shots'] for p in arr)
 sigs={};used=set()
 for p in arr:
  pid=p['pid'];fshots=[]
  for s in p['shots']:
   f=s['file']
   if f in shotmap:continue
   sha=hashlib.sha1(f.encode()).hexdigest()[:10]
   category='Мобильный экран' if 'mobile' in f else 'Первый экран' if '-hero' in f else 'После изменения' if '-probe' in f else 'Фрагмент'
   if shotids[f]:category=Fmap[shotids[f][0]]['category']
   shot=dict(id='S'+sha,aid=aid,sid=sid,pid=pid,agency=name,url=p['url'],date='2026-12-12',category=category,caption=short(s.get('t','')),px=s.get('pos',''),file='13_Screenshots/'+f,findings=' '.join(shotids[f]),role='Использован в разборе' if shotids[f] else 'Обзор страницы')
   shots.append(shot);shotmap[f]=shot;fshots.append(f)
  num=len(fshots);hero=next((x for x in fshots if x.endswith('hero.jpg')),'');mobile=next((x for x in fshots if x.endswith('mobile.jpg')),'')
  if 'Отрасли'==p['kind'] and re.search(r'industr|отрасл|sector|branche|manufactur|logisti|healthcare|real.estate|dentist',p['url'],re.I):p['signals']['Отраслевые страницы']=short(p['h1'])
  typ=p['kind'];srcrow=dict(pid=pid,aid=aid,sid=sid,agency=name,url=p['url'],requested=p['requested'],kind=typ,mode=p['mode'],date=p['date'],title=trim(p['title'],12),h1=trim(p['h1'],13),nShots=num,signals=', '.join(p['signals']),findings=' '.join(J[pid]),headingCount=len(p['headings']),headingOrder=join([short(x) for x in p['headings']],12),formCount=len(p['forms']),CTA=join([x[0] for x in p['ctas']],4),widgets=json.dumps(p['widgets'],ensure_ascii=False),firstShot='13_Screenshots/'+fshots[0] if num else '')
  allpages.append(srcrow)
  for k,v in p['signals'].items():
   if k not in sigs:sigs[k]=(pid,v)
   found.append(dict(id=pid+'-G'+str(list(rules).index(k)+1),aid=aid,sid=sid,pid=pid,agency=name,url=p['url'],feature=k,fragment=v,method='Лексический признак',screen=srcrow['firstShot']))
  for j,(label,dest,y) in enumerate(p['ctas']):
   if (sid,label.casefold()) in known:continue
   known.add((sid,label.casefold()))
   intent='Демонстрация' if match(label,'демо|demo|watch|try|попроб|посмотр') else 'Расчёт' if match(label,'cost|calcul|цен|стоим|рассчит|оцен|bereken|tarif|pricing|preis') else 'Диагностика' if match(label,'audit|check|assessment|scan|quiz|аудит|диагност') else 'Материал' if match(label,'скачать|открыть|download|explore|узнать|discover|view|see |bekijk') else 'Разговор' if match(label,'call|contact|kontakt|связ|meet|обсуди|book|term[i]|консультац|демонстрац') else 'Другое'
   ctas.append(dict(id=pid+'-C'+str(j),aid=aid,sid=sid,pid=pid,agency=name,url=p['url'],label=label,target=dest[:400] if dest.startswith(('http://','https://')) else '',intent=intent,y=y,location=typ,fields='Связь с формой не проверена',cold='Сначала дать образец' if intent=='Разговор' else 'Проверить ясность результата'))
  for j,(y,fields) in enumerate(p['forms']):
   if fields:
    forms.append(dict(id=pid+'-F'+str(j),aid=aid,sid=sid,pid=pid,agency=name,url=p['url'],count=len(fields),fields=join(fields,15),location=typ,mode=p['mode'],risk='Запрос телефона' if match(' '.join(fields),'телефон|phone|tel\\b') else 'Проверить обязательность',source=srcrow['firstShot']))
  if p['kind']=='Главная':
   actions=[c[0] for c in p['ctas'] if str(c[2]) and 0<=c[2]<900]
   signals=p['hints'];med=p['media'];text=p['hero']
   yctas=[c[2] for c in p['ctas'] if str(c[2]) and c[2]>=0]
   offer=next((t for t in (s.get('lines','').splitlines() for s in p['shots'] if s['file']==hero) for t in t if 55<len(t)<350 and cleanquote(t)!=cleanquote(p['h1'])),'')
   heroes.append(dict(aid=aid,sid=sid,agency=name,url=p['url'],heading=trim(p['h1'],16),subhead=trim(offer,12),audience=audience(p['h1']+' '+offer) if match(p['h1']+offer,'[а-я]') else 'См. заголовок',pain=signals.get('Боли',''),numbers=join(re.findall(r'\b\d+(?:[.,]\d+)?(?:%|[+]|\s*[₽€$])?',text),6),price=signals.get('Открытая цена',''),timing=signals.get('Сроки',''),guarantee='Упоминание' if match(text,'гарант|guarantee|garant') else '',cta1=next(iter(actions),''),cta2=next(iter(actions[1:]),''),media=join([f'{t[0]} {t[2]}×{t[3]}' for t in med],5),video='Есть тег' if any(t[0]=='VIDEO' for t in med) else '',demo=signals.get('Показ продукта',''),trust=join([k for k in ('Кейсы','Отзывы','Основатель') if k in signals]),mobile=join([trim(x,6) for x in p['mobile']],5),desktopShot='13_Screenshots/'+hero if hero else '',mobileShot='13_Screenshots/'+mobile if mobile else '',mode=p['mode'],firstCTA=min(yctas) if yctas else '',order=srcrow['headingOrder']))
  if typ=='Главная' or J[pid]:structures.append(srcrow)
 knownURLs={norm(p['url']) for p in arr}|{norm(p['requested']) for p in arr}
 discovered=get(Path('work/routes/'+sid+'.json')).get('discovered',{})
 for t,urls in discovered.items():
  for u in urls:
   routes.append(dict(id=sid+'-'+hashlib.sha1(u.encode()).hexdigest()[:12],sid=sid,aid=aid,url=u,kind=t,read=norm(u) in knownURLs))
 reason=join([e['error'] for e in errors[sid] if e['kind']=='Главная'],3)
 row=dict(sid=sid,aid=aid,agency=name,country=a['country'],url=url,final=h.get('url',''),state='Частично' if arr else 'Недоступен',access='Снимки и текст' if visual else 'Только текст' if arr else 'Ошибка доступа',pages=len(arr),visual=sum(bool(p['shots']) for p in arr),findings=len(m[sid]),screenCount=sum(len(p['shots']) for p in arr),types=join([p['kind'] for p in arr],24),signals=join(sigs.keys(),24),failure=reason if not h else '',discovered=sum(map(len,discovered.values())),cases='Обнаружен сигнал' if 'Кейсы' in sigs else 'На изученных страницах не найден маркер' if len(arr)>=3 and h else 'Неизвестно')
 srows.append(row)
 if not arr:bads.append(row)
 if h and domain(h['url'])!=domain(url):divert.append(row)
 matrix.append(dict(aid=aid,sid=sid,agency=name,url=url,pages=len(arr),**{k:sigs.get(k,[''])[0] if arr else '?' for k in rules}))
 if len(arr)<2 and arr:badlinks.append(row)
agencies=[]
for a in src:
 rs=[row for row in srows if row['aid']==a['aid']]
 agencies.append(dict(aid=a['aid'],originalID=a['originalID'],agency=a['agency'],country=a['country'],urls=' '.join(a['urls']),domains=len(rs),pages=sum(r['pages'] for r in rs),screens=sum(r['screenCount'] for r in rs),findings=sum(r['findings'] for r in rs),state='Частично' if any(r['pages'] for r in rs) else 'Недоступно',source=a['source'],line=a['line'],original=a['original']))
stats=[]
for k in rules:
 positive={r['aid'] for r in matrix if r[k] not in ('','?')}
 base={r['aid'] for r in matrix if r['pages']>=3 and r['sid'] in homes}|positive
 st={r['sid'] for r in matrix if r[k] not in ('','?')}
 bs={r['sid'] for r in matrix if r['pages']>=3 and r['sid'] in homes}|st
 stats.append(dict(feature=k,agencies=len(positive),checked=len(base),rate=round(len(positive)/len(base),5),unknown=len(src)-len(base),sites=len(st),checkedSites=len(bs),siteRate=round(len(st)/len(bs),5),unknownSites=len(sites)-len(bs),method='Лексическая разметка доступных страниц. Словарь в 15_Methodology.'))
ideas=[]
for p in sorted(Path('work').glob('ideas*.jsonl')):ideas.extend(readlines(p))
for l in Path('work/ideas_extra.txt').read_text('utf8').splitlines():
 if not '|' in l:g=l
 else:
  idea,how,test=l.split('|');ideas.append(dict(group=g,idea=idea,how=how,test=test))
for j,x in enumerate(ideas):x['id']='I%03d'%(j+1)
print('totals',len(agencies),len(allpages),len(shots),len(F),len(heroes),len(ctas),len(forms),len(ideas))
print(Counter(x['access'] for x in srows),Counter(x['state'] for x in agencies),len(freq),len(set(r['aid'] for r in F)))
print([(s['feature'],s['agencies']) for s in stats])
print('Redirects',[(x['sid'],x['final']) for x in divert])
print('Remaining card images',len([f for f in F if not f['shot']]))
print('Missing links',[(r['id'],r['filename']) for r in F if r['filename'] and not r['filename'] in shotmap])
print('Pages left',len(routes),sum(1 for r in routes if not r['read']))
fields=['Понятность','Конкретность','Узнавание','Интерес','Ценность','Сомнения','Доверие','Холодная аудитория','Дорогие услуги','Без кейсов','Оригинальность','Практичность','Масштаб','Соответствие']
tables={'agencies':agencies,'sites':srows,'researched_pages':allpages,'marketing_findings':F,'pain_points':sel(F,'id aid pid agency url pain painType industry audience quote description principle action adapt shot'),'marketing_mechanics':[dict(mid=mid,mechanic=next(r['mechanic'] for r in F if r['mid']==mid),agencies=len(freq[mid]),findings=' '.join(r['id'] for r in F if r['mid']==mid)) for mid in sorted(freq)],'trust_mechanics':[r for r in F if r['category'] in ['Доверие','Снижение риска','Возражения'] or r['mid'] in ['M14','M15','M16','M17','M18','M19','M20','M21','M27']],'objections':sel(F,'id aid pid url agency objection location description strong weak adapt'),'calls_to_action':ctas,'pricing_mechanics':[r for r in F if r['category'] in ['Цена','Калькулятор','Финансовые потери']],'interactive_elements':[r for r in F if r['category'] in ['Калькулятор','Квиз','Интерактив','Демонстрация','Форма']],'catalog_patterns':[r for r in F if r['category']=='Каталог' or r['mid'] in ['M22','M23','M24']],'screenshots':shots,'recommendations':sel(F,'id aid pid url agency place adapt example hypothesis now'),'signals':found,'site_matrix':matrix,'forms':forms,'first_screens':heroes,'statistics':stats,'original_ideas':ideas,'scores':[dict(id=r['id'],**dict(zip(fields,r['scores']))) for r in F]}
for k,v in tables.items():dump(db/(k+'.csv'),v)
dump(db/'attempts.csv',attempts);dump(pr/'Page_Queue.csv',[r for r in routes if not r['read']])
dump(pr/'Failed_Agencies.csv',bads);dump(pr/'Completed_Agencies.csv',[],srows[0].keys());dump(pr/'Remaining_Agencies.csv',[r for r in srows if r['pages']]);dump(pr/'Coverage.csv',srows)
write(db/'marketing_findings.jsonl','\n'.join(json.dumps(f,ensure_ascii=False) for f in F))
write(art/'data/findings.js','window.FINDINGS='+json.dumps(F,ensure_ascii=False).replace('</','<\\/')+';')
write(root/'15_Methodology/signals.json',json.dumps(flags,ensure_ascii=False,indent=2))
jsave(Path('work/pack.json'),{**tables,'structures':structures,'divert':divert})
def sql_value(x):return json.dumps(x,ensure_ascii=False) if isinstance(x,(list,dict)) else x
sql=db/'marketing_research.sqlite';tmp=Path('work/temp.sqlite')
if tmp.exists():tmp.unlink()
conn=sqlite3.connect(tmp)
for name,rows in tables.items():
 keys=list(dict.fromkeys(k for r in rows for k in r))
 pk={'agencies':'aid','sites':'sid','researched_pages':'pid','marketing_mechanics':'mid','statistics':'feature','site_matrix':'sid','first_screens':'sid'}.get(name,'id')
 cols=[]
 for k in keys:
  vals=[r.get(k) for r in rows if r.get(k) is not None and r.get(k)!='']
  typ='INTEGER' if vals and all(isinstance(v,int) for v in vals) else 'REAL' if vals and all(isinstance(v,(int,float)) for v in vals) else 'TEXT'
  rel={'aid':'agencies(aid)','sid':'sites(sid)','pid':'researched_pages(pid)','mid':'marketing_mechanics(mid)'}.get(k)
  cols.append('"'+k+'" '+typ+(' PRIMARY KEY' if k==pk else ' REFERENCES '+rel if rel else ''))
 conn.execute('CREATE TABLE "'+name+'" ('+','.join(cols)+')')
 conn.executemany('INSERT INTO "'+name+'" VALUES ('+','.join('?'*len(keys))+')',[[sql_value(r.get(k)) for k in keys] for r in rows])
conn.commit()
print('SQL',conn.execute('PRAGMA integrity_check').fetchall(),conn.execute('PRAGMA foreign_key_check').fetchmany(4))
conn.close();os.replace(tmp,sql)

