from pathlib import Path
import re, json, csv, sqlite3, os, hashlib, sys, collections, math, datetime
from collections import Counter,defaultdict
os.chdir(Path(__file__).resolve().parents[1])
w=Path('work'); db=Path('03_Database'); meth=Path('07_Methodology')
nd='Нет подтверждённых данных'
def lines(f):
 return [x.strip() for x in (w/f).read_text('utf-8-sig').splitlines() if x.strip() and not x.startswith('#')] if (w/f).is_file() else []
def save(p,s):Path(p).write_text(s,encoding='utf-8')
def fields(f,n):
 for l in lines(f):
  a=[s.strip() for s in l.split('|')]
  if len(a)!=n:print('INVALID',f,len(a),l[:100]);continue
  yield a
def csvout(p,arr,keys=None):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=keys or list(arr[0])); writer.writeheader();writer.writerows(arr)
def uid(prefix,s):return prefix+hashlib.sha1(s.encode()).hexdigest()[:8].upper()
def join(vals):return ', '.join(sorted(set(vals))) or nd
countries=dict(RU='Россия',KZ='Казахстан',BY='Беларусь')
I={};J={};T={};N={};F={}
for i,row in enumerate(fields('sector.txt',14),1):
 nm,earn,cost,flow,role,kpi,doc,sale,target,key,decision,gap,season,branches=row
 id=f'I{i:02}'
 I[id]=dict(industry_id=id,industry=nm,target=target,margin=earn,costs=cost,kpi=kpi)
 for sub in branches.split('/'):
  sub,types=sub.split(':');code,sub=sub.split(' ',1)
  j=uid('S',id+sub);J[j]=dict(subindustry_id=j,industry_id=id,subindustry=sub)
  for name in types.split(','):
   t=uid('T',name);N[name.lower()]=t
   T[t]=dict(type_id=t,subindustry_id=j,industry_id=id,business_type=name,ru_okved=code,kz_oked=code,by_oked=code,reference='X01–X06')
   F[t]=dict(type_id=t,business_type=name,model=sub,revenue=earn,costs=cost,kpi=kpi,roles=role,acquisition=sale,operations=flow,documents=doc,key_person=key,decision=decision,information=gap,season_region=season,target=target,status='D. Модель отрасли для проверки')
aliases=dict(fields('alias.txt',2)); changes={k:v for k,v in fields('merge.txt',2)}
src={};ms={}; unm=set()
for c in countries:
 for a in fields(c+'_s.txt',8):
  s,url,title,pub,date,kind,group,note=a
  src[s]=dict(source_id=s,url=url,title=title,publisher=pub,published=date,kind=kind,cluster=s if group=='-' else group,summary=note,country=c)
for s,url,title,pub,date,kind,c,note in fields('ref.txt',8):
 src[s]=dict(source_id=s,url=url,title=title,publisher=pub,published=date,kind=kind,cluster='X10' if s=='X11' else 'X12' if s=='X13' else s,summary=note,country=c)
for c in countries:
 for a in [*fields(c+'_m.txt',17),*(r for r in fields('extra.txt',17) if r[0][0]==c[0])]:
  m,refs,typ,reg,scale,code,title,dept,actor,story,impact,action,aware,flags,quote,freq,gap=a
  typ=aliases.get(typ,typ)
  t=N.get(typ.lower())
  if not t:unm.add(typ);continue
  code=changes.get(m,changes.get(code,code))
  if code=='skip':continue
  refs=','.join(dict.fromkeys(refs.replace(' ','').split(',')))
  if not all(x in src for x in refs.split(',')):print('REF',m,refs);continue
  ms[m]=dict(manifestation_id=m,problem_id=uid('P',code),country=c,type_id=t,industry_id=T[t]['industry_id'],region=reg,company=scale,mechanism=code,title=title,department=dept,actor=actor,situation=story,impact=impact,response=action,awareness=aware,flags=flags,quote=quote,frequency=freq,missing=gap,sources=refs)
if unm:print('UNMAPPED',';'.join(sorted(unm)))
def refs(a):return a['sources'].split(',')
def group(rows,key):
 d=defaultdict(list)
 for a in rows:d[key(a)].append(a)
 return d
groups=group(ms.values(),lambda a:a['problem_id'])
seg=group(ms.values(),lambda a:(a['type_id'],a['country']))
def distinct(rows):return {src[s]['cluster'] for a in rows for s in refs(a)}
cov=[]
for t,ty in T.items():
 for c in countries:
  rows=seg[t,c];k=len(distinct(rows))
  cov.append(dict(segment_id=c+t,country=c,industry_id=ty['industry_id'],type_id=t,business_type=ty['business_type'],n_groups=k,n_cases=len(rows),n_problems=len(set(a['problem_id'] for a in rows)),state=('Нет локального наблюдения' if not k else 'Один источник' if k==1 else 'Несколько источников'),next_step='Найти локальное свидетельство и проверить штат' if not rows else rows[0]['missing']))
def stats():
 return dict(sources=len(src),origins=len(set(s['cluster'] for s in src.values())),industries=len(set(a['industry_id'] for a in ms.values())),types=len(set(a['type_id'] for a in ms.values())),problems=len(groups),cases=len(ms),covered=sum(a['n_cases']>0 for a in cov),plan=len(cov))
def checkpoint(name):
 st=stats();s=' • '.join(f'{k} {v}' for k,v in st.items());print(s)
 csvout(db/'coverage.csv',cov)
 for f,r in [('industries',I),('subindustries',J),('business_types',T),('company_profiles',F),('sources',src),('problem_manifestations',ms)]:
  if r:csvout(db/(f+'.csv'),list(r.values()))
 con=sqlite3.connect(db/'research.sqlite')
 for f,r in [('industries',I.values()),('business_types',T.values()),('sources',src.values()),('problem_manifestations',ms.values()),('coverage',cov)]:
  r=list(r)
  if not r:continue
  con.execute('drop table if exists '+f);con.execute('create table '+f+' ('+','.join(r[0])+')');con.executemany('insert into '+f+' values ('+','.join('?' for x in r[0])+')',[tuple(x.values()) for x in r])
 con.commit();con.close()
 with (meth/'Research_Log.md').open('a',encoding='utf-8') as out:out.write('\n12.12.2026 — '+name+'  \n'+s+'\n')
 save(meth/'Research_Progress.md','# Состояние на 12 декабря 2026 года\n\n'+name+'\n\n'+s+'\n\nДоля сегментов с хотя бы одним наблюдением %.2f%%. Это нижний порог, полнота ответов по карточке отдельно не предполагается.'%(100*st['covered']/st['plan']))
 save(meth/'Remaining_Tasks.md','# Очередь по сегментам\n\nСначала подтвердить одиночные свидетельства, проверить экономику, размер и прямой спрос. Затем закрыть пробелы по странам.\n\n'+'\n'.join('- '+countries[a['country']]+' · '+a['business_type']+' — '+a['next_step'] for a in sorted(cov,key=lambda x:x['n_groups'])))
 save(meth/'Continue_Research.md','# Продолжение\n\nПоследняя запись — '+name+'. Сверить Research_Log.md и coverage.csv. Исходное задание в work/Brief.txt. Собирать факты согласно work/format.md. Сохранять ID, сверять псевдонимы в alias.txt, механизмы в merge.txt, независимость публикаций и модель компании. Не переносить сведения между странами. До обновления сделать копию всей папки. Черновые срезы формирует python work/core.py "название блока", итоговую базу пересобрать после проверки.\n\nТекущий объём — '+s)
if __name__=='__main__':checkpoint(sys.argv[1] if len(sys.argv)>1 else 'Обновление')



