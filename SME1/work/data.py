from core import *
from bisect import bisect_right
import shutil
for dirname in ['04_Industry_Reports','05_Rankings','06_Sources','08_Dashboard','work/preview']:Path(dirname).mkdir(exist_ok=True)
ms['R007']['sources']='RU006,RU005'
ms['R010']['sources']='RU008,RU007'
ms['B008']['impact']=ms['B008']['impact'].replace('сохранил полную загрузку','восстановил полную загрузку после простоя')
ms['B031']['impact']='42 тыс. BYN в месяц — весь маркетинг, включая труд. Расходы по отдельным каналам и отдача не раскрыты.'
ms['B031']['title']='Неизвестно, какие каналы привели покупателей при регулярных расходах на маркетинг'
src['BY026']['cluster']='BY012'
for s in ['BY041']:src[s]['cluster']='BY040'
checks={x['source_id']:x for x in csv.DictReader(open(w/'check.csv',encoding='utf-8-sig'))}
links=defaultdict(list)
for m,a in ms.items():
 for s in refs(a):links[s].append(a)
for s,r in src.items():
 q=links[s]; kind=r['kind']
 lim='Отбор и слова героя. Независимый аудит не проводился' if kind in ('интервью','кейс') else 'Корпоративный интерес, проверить со стороны клиента' if kind in ('поставщик','отчётность') else 'Вторичное сообщение, проверить первичные документы' if kind=='СМИ' else 'Не переносить за пределы источника и его периода'
 r.update(accessed='2026-12-12',industries=join(I[a['industry_id']]['industry'] for a in q) if q else 'Контекст',problem_ids=join(a['problem_id'] for a in q),confidence='Ограниченная' if kind in ['поставщик','форум','отзыв','вакансия'] or 'фрагмент' in r['summary'] else 'Высокая в границах документа' if kind in ['статистика','регулятор','классификатор','отчётность'] else 'Средняя',limitations=lim,http=checks.get(s,{}).get('http',nd))
 if r['published']=='-':r['published']=nd
rate=dict(KZT=.181734,BYN=27.4781,RUB=1,USD=83.0415,EUR=90.4654)
econ=[]; actual={'Заявленная потеря','Расчётная потеря','Штраф'}
for m,cat,period,lo,hi,ccy,note in fields('econ.txt',7):
 a=ms[m];lo=float(lo);hi=float(hi);assert hi>=lo>0
 if m=='B031':note='Весь маркетинг, включая оплату труда. Доля напрасных трат неизвестна'
 if m=='R055':period='2023 год'
 if m=='R029' and cat=='Затраты на устранение':note='Подрядчик сообщил о льготной цене за весь проект. Доля отдельной задачи неизвестна'
 econ.append(dict(economics_id=uid('E',m+period+cat),problem_id=a['problem_id'],manifestation_id=m,country=a['country'],category=cat,period=period,currency=ccy,low=lo,high=hi,rub_per_unit=rate[ccy],rub_low=round(lo*rate[ccy],2),rub_high=round(hi*rate[ccy],2),basis=note,sources=a['sources'],fx='X07' if ccy!='RUB' else 'RUB'))
E=group(econ,lambda r:r['manifestation_id'])
def money(e):
 return f"{e['low']:g}"+(f"–{e['high']:g}" if e['high']!=e['low'] else '')+' '+e['currency']+' ('+e['period']+'). '+e['basis']
def moneystr(e):return money(e).replace(f"{e['low']:g}",f"{e['low']:,.2f}".replace(',',' ').replace('.',',').removesuffix(',00')).replace(f"–{e['high']:g}",'–'+f"{e['high']:,.2f}".replace(',',' ').replace('.',',').removesuffix(',00'))
hand={row[0]:row[1:] for row in fields('rating.txt',7)}
names=dict(fields('names.txt',2)); crit='Неудобство|Поиск сведений|Повторный ввод или согласование|Повторная работа|Расход или задержка|Срыв заказа или потеря загрузки|Потеря маржи или клиента|Кассовый разрыв или списание|Остановка направления|Закрытие бизнеса'.split('|')
criteria='Распространённость,Частота,Денежный эффект,Время,Критичность,Срочность,Интерес владельца,Свободные деньги,Готовность платить,Повторяемость,Отрасли,Доступ к ЛПР,Измеримость'.split(',')
weights=[10,8,16,8,16,5,7,7,9,4,4,2,4]
time={'R057':(4,5,'ч на сводку, число исполнителей неизвестно'),'R063':(0.25,1/3,'ч на чертёж, историческое наблюдение'),'K011':(12,15,'ч ожидания в одном рейсе')}
sizes={}
for k,v in {'5–10':'B015 B016 B017','11–25':'R022 K007 K008 K009 K034 K052 K058 K059 K060','26–50':'B018 B019 B020 B036','51–100':'R057 R058 R804 B029 B030 B031 B032','101–250':'B010 B011 B012'}.items():
 for x in v.split():sizes[x]=k
reviews={};scores=[];reasons=[];P={};ev=[]
def state(a):return 'B' if a['manifestation_id'] in 'B001 R010 B018 R004 K003 K007 K063 B004 R801'.split() else 'C'
def confirmed(a):return a['manifestation_id'] in 'R028 R054 R058 B016 B025 B053 K036 K801'.split()
def mark(a,f):return f in a['flags']
for p,rows in groups.items():
 a=rows[0];code=a['mechanism'];ids=[r['manifestation_id'] for r in rows];n=len(distinct(rows));inds={r['industry_id'] for r in rows};cn={r['country'] for r in rows};ec=[e for m in ids for e in E[m]]
 title=names.get(code,a['title'])
 grade,chosen,severity,interest,pay,why=hand.get(code,('C',ids[0],'-','-','-','Отдельное свидетельство. '+a['missing']))
 assert chosen in ids,(code,chosen,ids)
 if grade!='C':assert n>=2,(code,n)
 v=ms[chosen];paid=any(confirmed(r) for r in rows)
 pts=[None]*13
 def add(i,value,ex):
  if value=='-':return
  pts[i-1]=int(value);reasons.append(dict(problem_id=p,criterion=i,criterion_name=criteria[i-1],points=int(value),weight=weights[i-1],justification=ex))
 if code in hand:
  add(5,severity,chosen+' — '+crit[int(severity)-1]+'. '+why)
  add(7,interest,chosen+' — '+(v['response'] if v['response']!='-' else v['situation']))
  add(9,pay,chosen+' — '+v['response'])
 if chosen in ['K001','K025','R007','R059']:
  e=E[chosen][0];add(3,bisect_right([0,5,10,25,50,100,200,500,1000,3000],e['rub_low']/1000),chosen+' — '+moneystr(e))
 if chosen in ['R063','K011']:
  h=time[chosen];add(4,bisect_right([0,.1,.25,.5,1,2,4,8,16,40],h[0]),chosen+' — '+str(h[0])+' '+h[2])
 if code=='manualcard':add(2,9,'R061 — ежедневная доставка. Использован порог рабочего дня, без умножения на год.')
 if code=='deliverydelay':add(6,9,'K021 — после праздничной даты партия теряет заказ за сутки')
 repeat=min(n,len(set((x['country'],x['type_id']) for x in rows)))
 if repeat>1:add(10,min(10,repeat),'Разных сегментов в пределах числа независимых групп — '+str(repeat))
 add(11,min(10,len(inds)),'Направления в базе — '+join(inds))
 meas=9 if pts[2] else 8 if any(e['category'] in ['Затраты на устранение','Расход'] for e in ec) else 7 if ec else 6 if chosen in time else 3
 add(13,meas,('Расчёт или сообщение об ущербе' if meas==9 else 'Раскрыт расход' if meas==8 else 'Известна денежная база' if meas==7 else 'Есть замер времени' if meas==6 else 'Зафиксировано последствие')+' — '+(join(e['manifestation_id'] for e in ec) if ec else chosen))
 weight=sum(wt for x,wt in zip(pts,weights) if x is not None);value=round(sum(x*wt for x,wt in zip(pts,weights) if x)*10/weight,1) if sum(bool(x) for x in pts)>=3 and any(pts[2:5]) else None
 P[p]=dict(problem_id=p,problem=title,level=grade,mechanism=code,countries=join(cn),industry_count=len(inds),case_count=len(rows),independent_groups=n,example=chosen,owner=any(mark(r,'O') for r in rows)*1,hidden=any(mark(r,'H') for r in rows)*1,paid=paid*1,financial=int(any(e['category'] in actual for e in ec)),basis=why,priority=value,weight_used=weight)
 scores.append(dict(problem_id=p,priority=value,weight_used=weight,**{f'q{i+1:02}':x for i,x in enumerate(pts)}))
 for r in rows:
  for s in refs(r):
   ev.append(dict(evidence_id=uid('V',s+r['manifestation_id']),manifestation_id=r['manifestation_id'],problem_id=p,source_id=s,role='Основа' if s==refs(r)[0] else 'Сопоставление',evidence=src[s]['summary'],cluster=src[s]['cluster']))
print(stats(),Counter(a['level'] for a in P.values()),{k:sum(x[k] for x in P.values()) for k in ['owner','hidden','paid','financial']})


titles='ID проблемы|Страна|Регион|Отрасль|Подотрасль|Тип бизнеса|Масштаб и компания|Подразделение|Бизнес-процесс|Категория|Название|Описание механизма|Рабочая ситуация|Участник|Ответственный|Заинтересованное лицо|Решение о расходе|Причина или механизм|Событие|Частота или период|Сезонность|Текущие действия|Документы|Программы|Данные|Ручные операции|Прямая потеря или оценка|Косвенные потери|Рабочее время|Упущенная прибыль|Риск для клиентов|Риск ошибки|Рост бизнеса|Зависимость от людей|Последствия|Цена бездействия|Слова участника|Осознание|Понимание последствий|Как справляются|Что не устраивает|Текущие расходы|За что платят|Поиск выхода|Отказ от расходов|Повод к поиску|Потери за месяц|Потери за год|Метод|Исходные данные|Валюта|Рубли|Значимость из 100|Финансовая возможность|Признак оплаты|Источники|Публикации|Типы источников|Группы источников|Свидетельства|Цитата|Локальный уровень|Ограничивающие данные|Пробел|Проверить'.split('|')
assert len(titles)==65
hyp=[dict(hypothesis_id=uid('H',m+q),manifestation_id=m,level='D',hypothesis=q,test=test) for m,q,test in fields('hyp.txt',3)]
cards=[];brief=[];scoremap={s['problem_id']:s for s in scores}
def hy(s):return 'Гипотеза — '+s
def known(s):return nd if s in ('-',None,'') else s
for m,a in ms.items():
 p=a['problem_id'];pr=P[p];t=a['type_id'];i=a['industry_id'];b=T[t];f=F[t];ss=[src[s] for s in refs(a)];ec=E[m]
 cl='Прямой или отраслевой сигнал расхода' if confirmed(a) else 'Косвенно или общий бюджет' if mark(a,'P') else nd
 if m in ['R029','R066']:a['awareness']='-'
 if m=='R029':a['response']='По словам подрядчика, в 2024 г. заплатили 230 тыс. ₽ за 1С:УНФ и организацию учёта на льготных условиях. Владелец отказался от части комплектаций.'
 if m=='R059':a['response']+=' По словам владельцев, страхового возмещения не было.'
 if m=='R007':a['sources']='RU006,RU005'
 txt=' '.join([a['situation'],a['impact'],a['response']])
 vals={1:p,2:countries[a['country']],3:a['region'],4:I[i]['industry'],5:J[b['subindustry_id']]['subindustry'],6:b['business_type'],7:a['company'],8:a['department'],9:a['title'],10:pr['problem'],11:a['title'],12:pr['problem'],13:a['situation'],14:a['actor'],16:hy(a['actor']),17:hy('владелец или руководитель направления «'+a['department']+'»'),18:a['situation'],19:a['title'],20:a['frequency'],22:a['response'],25:hy(f['information']),27:join(moneystr(e) for e in ec if e['category'] in actual),29:a['impact'] if mark(a,'T') else nd,35:a['impact'],37:a['quote'],38:int(a['awareness']) if a['awareness'].isdigit() else nd,40:a['response'],41:a['title'],42:join(moneystr(e) for e in ec if e['category']=='Затраты на устранение'),43:a['response'] if mark(a,'P') else nd,44:a['response'] if a['awareness'] in ('4','5') else nd,47:join(moneystr(e) for e in ec if e['category'] in actual and e['period']=='месяц'),48:join(moneystr(e) for e in ec if e['category'] in actual and 'год' in e['period']),49:join(e['basis'] for e in ec),50:join(moneystr(e) for e in ec),51:join(e['currency'] for e in ec),52:join(e['category']+' '+str(e['rub_low'])+('–'+str(e['rub_high']) if e['rub_high']!=e['rub_low'] else '') for e in ec),53:pr['priority'],55:cl,56:'\n'.join(s['url'] for s in ss),57:join(s['published'] for s in ss),58:join(s['kind'] for s in ss),59:len(distinct([a])),60:' '.join(s['summary'] for s in ss),61:a['quote'],62:state(a),63:pr['basis'] if pr['mechanism'] in hand else nd,64:a['missing'],65:a['missing']}
 if pr['mechanism'] in ('seasonal','frost','glut','stockcredit','weathercrop','heatfail','peak','belowcost','deliverydelay'):vals[21]=a['frequency']
 if mark(a,'O'):vals[15]=hy(a['actor'])
 if m in ['R058','R054']:vals[45]=a['response'] if m=='R058' else nd
 if m in ['R013','K009','K019','K035','B032','K060']:vals[33]=a['impact']
 if a['mechanism'] in ['owner','ownershift','keyperson','clientexit','handoff','succession']:vals[34]=a['situation']
 if a['mechanism'] in ['clientexit','deliverydelay','handoff','deadline','booking']:vals[31]=a['impact']
 if a['mechanism'] in ['reentry','manualcard','deferredjob','manualreport','consumables','jobchange','docsearch']:vals[26]=a['situation']
 if a['mechanism'] in ['booking','calcerror','jobchange','reentry','manualcard','subproof']:vals[32]=a['impact']
 vals[24]=join(u for u in ['1С','Excel','ERP','WMS','Power BI','МойСклад','amoCRM','ЕСУТД','Google'] if u in txt)
 vals[23]=join(re.findall(r'\b(?:накладн\w+|акт(?:ы|а|ов)?\b|сч[её]т\w*|черт[её]ж\w*|путев\w+ лист\w*|заявк\w*|договор\w*|смет\w*|таблиц\w*|техкарт\w*|реестр\w*|декларац\w*)',txt,re.I))
 card={name:known(vals.get(j)) for j,name in enumerate(titles,1)}
 card.update({'ID проявления':m,'ID источников':a['sources'],'Диапазон штата':sizes.get(m,nd),'Уровень механизма':pr['level'],'Скрытый аспект':int(mark(a,'H')),'Участие владельца':int(mark(a,'O')),'Отраслей':pr['industry_count']})
 cards.append(card)
 brief.append({k:card[k] for k in 'ID проявления|Название|Страна|Отрасль|Тип бизнеса|Подразделение|Рабочая ситуация|Последствия|Текущие действия|Регион|Масштаб и компания|Диапазон штата|Участник|Частота или период|Программы|Осознание|Локальный уровень|Уровень механизма|Скрытый аспект|Участие владельца|Признак оплаты|Проверить|ID проблемы|ID источников'.split('|')})
 a.update(size_band=sizes.get(m,nd),local_grade=state(a),paid_signal=int(confirmed(a)),owner=int(mark(a,'O')),hidden=int(mark(a,'H')),time_signal=int(mark(a,'T')),error_signal=int(mark(a,'E')))
 for k in a:
  if a[k]=='-':a[k]=nd
for a in cov:
 rows=seg[a['type_id'],a['country']]
 a.update(n_groups=len(distinct(rows)),sized=sum(r['size_band']!=nd for r in rows),with_cost=sum(any(e['category'] in actual for e in E[r['manifestation_id']]) for r in rows))
 a['state']='Несколько источников' if a['n_groups']>1 else 'Одна группа источников' if rows else 'Нет локального наблюдения'
for t,f in F.items():
 rows=[r for r in ms.values() if r['type_id']==t]
 f.update(departments=join(r['department'] for r in rows),sales=f['acquisition']+' → '+f['operations'].split(' → ')[0],supplier='Проверить условия по статьям — '+f['costs'],employee_control='Проверить по документам — '+f['documents'],owner_control='Сопоставить с учётом — '+f['kpi'],intuitive='Проверить, на каких данных основано решение «'+f['decision']+'»',errors=join(r['title'] for r in rows if r['error_signal']),growth=join(r['title'] for r in rows if r['owner']),scaling='Уточнить роль сотрудника при росте — '+f['key_person'],local_evidence=join(r['manifestation_id'] for r in rows),closure=join(r['manifestation_id'] for r in rows if 'закры' in r['impact'].lower() or 'закры' in r['response'].lower()))

scenario=[]
for j,level in enumerate(['Нижний','Базовый','Верхний']):
 for m,qty,days,rates,unit,comment in [('R015',6000000,60,[.10,.20,.30],'годовая ставка','Замещение 100% долга на 60 дней. Ставки условные. Без кредита денежный расход может быть нулевым.'),('K011',1,[12,13.5,15][j],[332259/160]*3,'KZT за час','Один водитель, 160 ч в месяце условно. Медиана X14 вместо ставки водителя. Не весь простой оплачивается как труд.'),('R057',1,[4,4.5,5][j],[73871/160]*3,'RUB за час','Один исполнитель, 160 ч за месяц условно. Медиана X12, без взносов. Число сводок в месяц неизвестно.')]:
  cc='KZT' if m=='K011' else 'RUB'
  amount=qty*days*rates[j]/(365 if m=='R015' else 1)
  scenario.append(dict(scenario_id=m+str(j),manifestation_id=m,scenario=level,amount=round(amount,2),currency=cc,rub=round(amount*rate[cc],2),base=qty,duration=days,coefficient=rates[j],unit=unit,formula='база × дни × ставка / 365' if m=='R015' else 'люди × часы × стоимость часа',assumption=comment,source_ids=ms[m]['sources']+{'R015':'','K011':',X14,X07','R057':',X12'}[m]))
tables=dict(industries=list(I.values()),subindustries=list(J.values()),business_types=list(T.values()),company_profiles=list(F.values()),problems=list(P.values()),sources=list(src.values()),problem_manifestations=list(ms.values()),problem_economics=econ,problem_scores=scores,score_reasons=reasons,evidence=ev,hypotheses=hyp,coverage=cov,scenarios=scenario)
def export():
 con=sqlite3.connect(db/'next.sqlite')
 con.execute('PRAGMA foreign_keys=ON')
 keys={f:list(rows[0])[0] for f,rows in tables.items()}
 for f,arr in tables.items():
  csvout(db/(f+'.csv'),arr)
  schema=[]
  for k in arr[0]:
   dtype='REAL' if re.fullmatch('q[0-9][0-9]',k) or k in ('priority','low','high','rub_per_unit','rub_low','rub_high') else 'INTEGER' if all(type(r[k])==int for r in arr) else 'TEXT'
   ref=next((j for j,val in keys.items() if val==k and j!=f and j not in ('company_profiles','problem_scores','score_reasons')),None)
   schema.append('"'+k+'" '+dtype+(' PRIMARY KEY' if k==keys[f] and f!='score_reasons' else '')+(' REFERENCES '+ref+'('+k+')' if ref else ''))
  if f=='score_reasons':schema.append('PRIMARY KEY(problem_id,criterion)')
  con.execute('CREATE TABLE '+f+'('+','.join(schema)+')')
  con.executemany('INSERT INTO '+f+' VALUES('+','.join('?' for k in arr[0])+')',[tuple(r.values()) for r in arr])
 con.execute('CREATE VIEW local_cases AS SELECT a.*,p.problem,p.level,p.priority,t.business_type,i.industry FROM problem_manifestations a JOIN problems p USING(problem_id) JOIN business_types t USING(type_id) JOIN industries i ON i.industry_id=a.industry_id')
 assert con.execute('pragma integrity_check').fetchone()[0]=='ok' and not con.execute('pragma foreign_key_check').fetchall()
 con.commit();con.close();os.replace(db/'next.sqlite',db/'research.sqlite')
 csvout(db/'cards_65.csv',cards)
 save(db/'business_problems.jsonl',''.join(json.dumps(dict(problem=a,score=scoremap[p],cases=[dict(card=cards[list(ms).index(r['manifestation_id'])],economics=E[r['manifestation_id']]) for r in groups[p]]),ensure_ascii=False)+'\n' for p,a in P.items()))
 shutil.copyfile(db/'sources.csv','06_Sources/Registry.csv')
 csvout('06_Sources/URL_Check.csv',[x for s,x in checks.items() if s in src])
 save('06_Sources/Search_Log.md','# Поисковые запросы и замечания\n\n'+'\n\n'.join('## '+countries[c]+'\n\n'+'\n'.join('- '+v for v in lines(c+'_q.txt')) for c in countries)+'\n\n## Повторный поиск\n\nПрокат Актау автомобиль продан. Спор аренда Жамбылская область. Плата за полку Павлодар. Франчайзи регламент списания. Убыточные фестивали Минск. Ломбарды реализация залога Банк России. Дополнительные запросы по суммам и именам участников.\n')
 print({c:(len(set(r['problem_id'] for r in ms.values() if r['country']==c)),sum(r['country']==c for r in ms.values()),sum(r['country']==c and bool(r['n_cases']) for r in cov),sum(r['country']==c for r in src.values())) for c in countries})
 print(len(econ),len(set(e['problem_id'] for e in econ)),len(J),sum(r['n_groups']>=2 for r in cov),sum(r['sized']>0 for r in cov),len(ev),[x['mechanism'] for x in P.values() if len(x['countries'])>6])
if __name__=='__main__':export()


