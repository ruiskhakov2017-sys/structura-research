from crawl import *
from features import *
from urllib.parse import urlparse
import sqlite3,os,math
from collections import defaultdict, Counter
from pathlib import Path
art=root/'02_Визуальная_библиотека'
sh=root/'13_Screenshots'
checks=get(Path('work/checks.json'))
def keep(f):
 if not f or f not in checks:return False
 s=checks[f]
 return s[1]>=5 and s[3]<=.985 and s[2]>=.3 and (sh/f).exists()
def dump(path,rows,keys=None):
 if not keys:keys=list(dict.fromkeys(k for r in rows for k in r))
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader()
  for row in rows:
   w.writerow({k:(json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else "'"+v if isinstance(v,str) and v.startswith(('=','@','+','-')) else v) for k,v in row.items()})
def readlines(p):return [json.loads(l) for l in p.read_text('utf-8-sig').splitlines() if l.strip()]
def write(p,t):p.write_text(t.strip()+'\n','utf8')
def jsave(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False),'utf8')
def compact(t,n=100):return clean(t)[:n]
def short(t):return trim(t,8)
def address(u):
 try:return domain(u).encode('idna').decode()
 except:return domain(u)
byid={a['aid']:a for a in src}
sourcemap={address(u):sid for sid,a,u in sites}
aidof={sid:a['aid'] for sid,a,u in sites}
homeurl={sid:u for sid,a,u in sites}
modes=defaultdict(list);pages={};attempts=[];failed=defaultdict(list)
processed=Path('work/processed')
for f in sorted(processed.glob('*.json')):
 d=get(f)
 if not d:continue
 sid=d['sid'];pid=d['pid']
 if not d.get('error'):
  if d['kind']=='Главная':sourcemap[address(d['url'])]=sid
  if d['mode']=='Браузер' and pid in pages:
   t=pages[pid]
   if len(d.get('headings',[]))<2 and len(t.get('headings',[]))>2:d['headings']=t['headings']
   d['requested']=t['requested'];d['anchor']=t['anchor'];d['kind']=t['kind']
  pages[pid]=d;modes[pid].append(d['mode'])
 else:failed[sid].append(d)
 attempts.append({k:d[k] for k in ['pid','sid','aid','requested','url','status','mode','kind','error']})
for pid,d in pages.items():
 d['shots']=[s for s in d.get('shots',[]) if keep(s['file'])]
 d['mode']='Браузер со снимком' if d['shots'] else 'Браузер, текст' if 'Браузер' in modes[pid] else d['mode']
 if d['kind']=='Главная':d['requested']=homeurl[d['sid']]
def key(s):return norm(s).replace('http://','https://')
original=set(get(Path('work/original_ids.json')))
byurl={};bysig={};aliases={};unique={};bysite=defaultdict(list)
for pid,d in sorted(pages.items(),key=lambda kv:(kv[1]['kind']!='Главная',kv[0] not in original,not kv[1]['shots'],kv[0])):
 sid=d['sid']
 old=byurl.get((sid,key(d['url']))) or bysig.get((sid,d['sig']))
 if old:
  aliases[pid]=old
  for s in d['shots']:
   if not any(x['file']==s['file'] for x in unique[old]['shots']):unique[old]['shots'].append(s)
 else:
  unique[pid]=d;bysite[sid].append(d)
  bysig[sid,d['sig']]=pid
 byurl[sid,key(d['url'])]=byurl[sid,key(d['requested'])]=old or pid
print('raw',len(pages),'unique',len(unique),'tries',len(attempts),flush=True)
target={};targs={}
for f in Path('work/target').glob('*.json'):
 d=get(f)
 for x in d.get('items',[]):target[x['key']]=d
 for shot in d.get('shots',[]):
  if keep(shot['file']):targs[shot['key']]=shot
def resolve(a,u):
 sid=sourcemap.get(address(u))
 if not sid and a:sid=next((k for k in aidof if aidof[k]==a),None)
 if not sid:raise ValueError((a,u))
 pid=byurl.get((sid,key(u)))
 if not pid:
  pid=make(sid,byid[aidof[sid]],u,'Разбор')['pid']
  if pid in unique:return unique[pid]
  d=dict(pid=pid,sid=sid,aid=aidof[sid],url=u,requested=u,kind='Ручной разбор',title='',mode='Чтение страницы',anchor='',length='',status='',error='',date='2026-12-12',headings=[],h1='',signals={},ctas=[],forms=[],widgets={},hero='',mobile=[],media=[],hints={},height=0,shots=[],links=0)
  unique[pid]=d;bysite[sid].append(d);byurl[sid,key(u)]=pid
 return unique[pid]
experts=[]
for part in ['cis','world','ux','design','plus','more','sol','task']:
 path=db/('expert_'+part+'.jsonl')
 if not path.exists():continue
 for i,r in enumerate(readlines(path),1):
  if (part,i) in [('ux',14),('ux',24)]:continue
  name=part+str(i)
  p=resolve(r.get('aid',''),r['url'])
  if part=='more':
   p=unique[byurl[next(s for s,a in aidof.items() if a==r['aid'] and (s,key(r['url'])) in byurl),key(r['url'])]]
   assert p['aid']==r['aid'],(name,r['aid'],p['aid'])
  r['id']=name.upper();r['pid']=p['pid'];f=r.get('filename','')
  if name in targs:
   s=targs[name]
   if cleanquote(s['lines'])==cleanquote(r['quote']):
    p['shots'].append(s);f=s['file']
  if not keep(f):
   f=next((z['file'] for z in p['shots'] if len(cleanquote(r['quote']))>=6 and cleanquote(r['quote']) in cleanquote(z.get('lines','')) and 'mobile' not in z['file']),'')
  if r['id']=='CIS7':f='W2-01-03-b0.jpg'
  if r['id']=='CIS22':f='W2-02-01-22f4bc8d4-hero.jpg'
  if r['id']=='CIS5':f='EX-cis4.jpg'
  if r['id']=='CIS27':r['description']='На первом шаге восемь направлений. Указаны срок, состав версии, поддержка, опции и похожие проекты. В текстовой версии — от 1 млн ₸, в локализованной версии на снимке — от 177 тыс. ₽. Условия зависят от выбранного региона.'
  r['filename']=f if keep(f) else ''
  if f and not any(s['file']==f for s in p['shots']) and keep(f):
   print('Check manually',name,f)
   p['shots'].append(dict(file=f,pos='',t=r['title'],lines=r['quote']))
  raw=target.get(name,{}).get('text','')
  r['check']='Сверено повторным рендером' if cleanquote(r['quote']) in cleanquote(raw) else ('Визуальная рецензия' if part in ['ux','design','plus'] else 'Повторное чтение экспертом')
  if part=='more' and 'рендером' not in r['check']:r['check']='Сверка с сохранённым текстом'
  experts.append(r)
for part in ['picks','picks2']:
 for n,l in enumerate(Path('work/'+part+'.txt').read_text('utf8').splitlines(),1):
  sidshot,cat,title,quote,description,pain,strong,weak,adapt,example=l.strip().split('|')
  sid,suffix=sidshot.split('/')
  p=unique[sid+'-00'];f=sid+'-'+suffix+'.jpg'
  s=next((z for z in p['shots'] if z['file']==f),{})
  if not s:print('no shot',f)
  if sid=='W2-01-11b':quote='Пакет "Базовый"'
  experts.append(dict(id=('VIS' if part=='picks' else 'VISB')+str(n),pid=p['pid'],url=p['url'],title=title,quote=quote,category=cat,description=description,pain=pain,principle=strong,strong=strong,weak=weak,adapt=adapt,example=example,place='',location='Главная, '+('первый экран' if suffix=='hero' else 'высота '+str(s.get('pos','?'))+' px'),filename=f if s else '',check='Снимок и текст блока'))
for sid,path,title,head,cat,q,desc,pain,strong,weak,adapt,example in [
 ('W2-08-16','ki-tools/','Инструмент на каждый узкий вопрос','Kostenlose KI-Tools online','Каталог','KI Tool Finder','В одном разделе есть расчёты для звонков, лидов и процессов, генераторы ответов и подбор инструмента.','Общий аудит кажется слишком большим первым шагом.','Посетитель выбирает результат, который нужен сегодня.','Разные назначения в одном списке требуют навигации.','Разнести проверку затрат, готовности и подбор примера на три маршрута.','«Посчитать стоимость проверки счёта» рядом с «Собрать образец ответа».'),
 ('W2-20-12','sztuczna-inteligencja/asystent-ai-rag/','Три места хранения на одной шкале выбора','Asystent AI na dokumentach firmy','Возражения','Kiedy go wybrać','В таблице сравнивают сервер клиента, частное облако подрядчика и облачный аккаунт компании. У каждого указаны расположение данных и повод выбрать его.','Клиенту нужно понимать, где окажутся документы.','Выбор привязан к ограничениям и ресурсам компании.','Общая таблица не описывает конкретный договор.','Сопоставить допустимое место обработки с доступной инфраструктурой клиента.','«Можно ли передать документ за пределы вашей сети?» Показать допустимые варианты по ответу.'),
 ('W2-22-06','','Длинное меню с отдельным входом в автоматизацию','Turn your website into a growth engine','Каталог','AI Automation','В навигации выделена автоматизация рядом с многоуровневыми разделами разработки, маркетинга и дизайна.','Пользователю с готовой задачей приходится обходить множество услуг.','Выделенный вход сокращает путь к направлению.','Страница по ссылке не открылась при проверке.','Сохранить прямой вход в сценарии и показать примеры прямо в меню.','«Автоматизация заказов» с быстрым выбором почты или сайта.')]:
 a=byid[aidof[sid]]
 h=resolve(a['aid'],homeurl[sid]);h.update(kind='Главная',title=head if not path else a['agency'],h1={'W2-08-16':'KI-Beratung für Unternehmen','W2-20-12':'','W2-22-06':head}[sid],mode='Текст веб-версии')
 p=resolve(a['aid'],homeurl[sid]+path);p.update(title=head,h1=head,mode='Текст веб-версии')
 experts.append(dict(id='WEB'+sid[3:].replace('-',''),pid=p['pid'],url=p['url'],title=title,quote=q,category=cat,description=desc,pain=pain,principle=strong,strong=strong,weak=weak,adapt=adapt,example=example,place='',location='Раздел '+head,filename='',check='Прямое чтение веб-версии'))
probes=[]
for file in sorted(Path('work/probes').glob('*.json')):
 x=get(file);p=unique.get(x['id']+'-00')
 if not p or not x.get('file') or not keep(x['file']):continue
 p['shots'].append(dict(file=x['file'],pos='',t='После изменения ползунка',lines=''))
 probes.append(dict(id='PROBE-'+x['id'],pid=p['pid'],agency=byid[p['aid']]['agency'],url=p['url'],old=x['before'][0],new=x['after'][0],was=' / '.join(x['was'][:6]),became=' / '.join(x['became'][:6]),file=x['file']))
if probes:dump(db/'interaction_checks.csv',probes)
print('probes',len(probes),'experts',len(experts),'no shot',[(r['id'],r['title'][:18]) for r in experts if not r['filename']])
jsave(Path('work/experts.json'),experts)
print('missing',[(sid,u) for sid,a,u in sites if not bysite[sid]])
jsave(Path('work/combined.json'),dict(pages=unique,attempts=attempts,experts=experts,aliases=aliases))
