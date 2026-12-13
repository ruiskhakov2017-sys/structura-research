from base import *
brief=read(work/'Brief.txt')
fields=re.findall(r'^\d+\. (.+?)\.$',brief.split('## 16. ')[1].split('## 17. ')[0],re.M)
assert len(set(fields))==82
def brfields(i):return re.findall(r'^[A-P]\. (.+?)\.$',brief.split('### Лист '+str(i)+'. ')[1].split('### Лист')[0],re.M)
def tab(n,names,k):
 rr=lines(n+'.txt',k);head=names.split()
 assert len(head)==k
 return [dict(zip(head,a))for a in rr]
def index(n,k):return {a[0]:a for a in lines(n+'.txt',k)}
fam=index('families',13)
profile=index('profiles',10)
techrefs=keyed(tab('refs','id title scope url',4),'id')
for r in techrefs.values():r.update(accessed='2026-12-12')
core=tab('cores','base_id task manifestations role shared functions adaptation product templates',9)
prod=tab('products','product_id product manifestations role shared reason platform sequence independent together boundary',11)
bycore={}
for c in core:
 for m in c['manifestations'].split():
  assert m in M and m not in bycore,m
  bycore[m]=c
 c['category']=c['product'].split('.')[0]
for c in core+prod:
 ids=c['manifestations'].split()
 c.update(problems=join(M[m]['problem_id'] for m in ids),problem_count=len(set(M[m]['problem_id'] for m in ids)),case_count=len(ids),industries=join((cards[m]['Отрасль']for m in ids),'\n'),types=join((cards[m]['Тип бизнеса']for m in ids),'\n'),industry_count=len(set(M[m]['industry_id'] for m in ids)))
g={};tests={};alts=defaultdict(list)
for letter in 'RKB':
 local=index(letter,12);local.update(index(letter+'fix',12));g.update(local)
 tests.update(dict(lines('test'+letter+'.txt',2)))
assert set(g)==set(tests)==set(M)
assert set(bycore)=={m for m,x in g.items()if x[1]!='ORG'}
for c in core:
 ids=c['manifestations'].split()
 c['technology']=join(fam[g[m][1]][1] for m in ids)
 c['connections']=join((m+' · '+fam[g[m][1]][9] for m in ids),'\n')
for n in ('ai','plain'):
 for a in lines(n+'.txt',10):
  assert a[0] in bycore
  alts[a[0]].append(a)
codes=dict(zip('ABCDEFGHIJKL',['Полное устранение при условиях','Существенное уменьшение','Частичное уменьшение','Предотвращение','Раннее обнаружение','Прогноз риска','Поддержка решения','Контроль процесса','Нужны изменения в работе','Технология нецелесообразна','Технический способ не найден','Не хватает данных']))
grades=dict(zip('ABCDE',['Проверен сопоставимый аналог','Подтверждены компоненты','Нужен прототип','Зависит от неизвестных условий','Техническая возможность не подтверждена']))
aini=['','ИИ не требуется','ИИ возможен как дополнение','ИИ полезен при указанных условиях','ИИ составляет основу варианта','Сочетание моделей','ИИ нецелесообразен']
levels=['Вне шкалы','Простая обработка','Связь реестров','Прикладная система','Сложные зависимости','Специализированная платформа']
au=['Вне шкалы','Показ сведений','Поиск отклонений','Рекомендации','Подготовка на согласование','Ограниченные действия','Контроль цепочки операций']
laws={'RU':'РФ. Уточнить место сбора и хранения, основания обработки и порядок уведомления при передаче за рубеж. L01, L05.','KZ':'Казахстан. Уточнить размещение базы, основания доступа и условия передачи за границу. L02, L06.','BY':'Беларусь. Проверить основание обработки, получателя и защиту данных в стране назначения. L03.'}
goal={'UNIT':'не принимать убыточную ставку из-за пропущенной статьи','CASH':'согласовать финансирование до недостатка денег','DEBT':'вовремя проверить расхождение с плательщиком','CAP':'сравнить последствия до подписания обязательств','DEMAND':'проверить причину падения до изменения расходов','COST':'пересмотреть расход по конкретной статье','LOAD':'дать заказчику выполнимое окно','SKILL':'поручать работу после подтверждения навыка','STOCK':'исключить неподтверждённое обещание наличия','TRACE':'восстановить маршрут спорного объекта','DOC':'выдать проверенную версию до начала работ','CASE':'не оставлять клиента без ответственного','MATCH':'исправить источник расхождения до следующей операции','QC':'вернуть отклонение на проверку до выдачи','RISK':'разобрать исключение до принятия обязательства','EVENT':'раньше сообщить о риске срыва','PLAN':'предложить выполнимый вариант с объяснением','ORG':'договориться об ответственности'}
hard='K015 K017 R054 R061 R066 R051 B802 R062 R804 K062 R068 R024 B063 B052 K045 R063 K056 K802 K010 B024 R047'.split()
extra={'R054':'M13 M11','R061':'T02','R063':'T05','R051':'M11','B802':'M11','K015':'M05','R068':'M05','R057':'M02 M13','R029':'M13','R058':'M07','R043':'M08','R067':'A17','B031':'M14 M15','R011':'M16 M18','B022':'M16 M18','B018':'M16 M18','B019':'M16 M18','R010':'M17 M18','K047':'T04'}
special={'R054':'Только при общем идентификаторе каждой строки, поддержке импорта всеми базами и подтверждении приёма без повторного набора, включая исправления.','R061':'При разрешённой электронной карте, терминале или печати в цехе и доступном на месте резерве актуальных версий можно исключить поездки за бумагами.'}
analytics=set('UNIT CAP CASH DEBT COST DEMAND STOCK LOAD PLAN'.split())
def prep(m):
 r=M[m];b=cards[m];p=r['problem_id']
 return dict(**r,global_title=P[p]['problem'],global_grade=P[p]['level'],country_name=b['Страна'],industry=b['Отрасль'],subindustry=b['Подотрасль'],business_type=b['Тип бизнеса'],source_urls=b['Источники'],economics=json.dumps(eco[m],ensure_ascii=False),priority=P[p]['priority'],original_card=json.dumps(b,ensure_ascii=False))
orig={m:prep(m)for m in M}
def build(m,alt=None):
 r=orig[m];b=cards[m];pid=r['problem_id'];cc=bycore.get(m,{})
 _,f,st,n,offer,trig,data,steps,res,limits,metric,ex=g[m]
 _,techname,role,key,cause,calc,risk,gone,less,links,refs,dif,auto=fam[f]
 org=f=='ORG'; main=not alt
 if m in special:
  st='A'+st[1:];steps+=' '+special[m]
  if m=='R054':steps=steps.replace('Только при общем','Повторный ввод исчезает только при общем')
  else:steps=steps.replace('При разрешённой','При разрешённой')
 if m=='R001':steps=steps.replace('Разделить дневные','При положительном остатке с чека разделить дневные')
 rawsteps=steps;rawres=res
 recid=('O-' if org else 'S-')+m
 sid=recid
 mode=f;namebase=n;test=tests[m].replace('Назначить зарплату на 20-е,','При нехватке остатка до зарплаты назначить зарплату на 20-е,').replace('Из четырёх отгрузок одна','Из четырёх отгрузок по одному платью одна')
 why='Проверку можно повторить по первичным данным. Начните с короткой выборки и ручного подтверждения спорных строк.'
 if f in ('EVENT','CASE','DOC','QC','RISK','TRACE','SKILL'):why='Первую проверку можно провести по журналу и утверждённому порядку. До назначения ответственного автоматический сигнал бесполезен.'
 cond=why
 if m in special:cond=steps.split('. ')[-1]
 if org:cond=limits
 whyai='Для проверки достаточно согласованных полей и явных условий. Ошибку можно локализовать до строки источника.'
 aiq=6 if org or m in 'R062 R024 K015 K056 B063 B052 K802 K039 K062 B049 B062 K041'.split() else 2 if any(int(profile[z[1]][2]) in (3,4,5) for z in alts[m]) else 1
 model='Модель не нужна. Расчёт или проверка по правилам.';add='';extraRisk='Модель не участвует.';adv=why
 if f=='ORG':whyai='Модель не может заменить недостающее подтверждение или полномочия.';model='Не применяется.'
 elif aiq==6:whyai='Важен проверяемый результат. Доверять модели допуск, расчёт или решение о человеке слишком рискованно.'
 if not org:refs+=' '+extra.get(m,'')+' T06'
 if m in hard or f in ['EVENT','CASE','QC','LOAD']:dif=str(max(int(dif),3))
 if m in 'R051 R054 R066 B802 K015 R804'.split():dif='4'
 if m in 'R054 R061 R066 R804 K015'.split():auto='4'
 if alt:
  _,mode,n,offer,steps,res,cond,lim,test,ex=alt
  if m=='R063':steps=steps.replace('Для выдачи сверлить только по утверждённому номеру, принадлежность детали подтверждает мастер.','Мастер сверяет номер и принадлежность детали перед выдачей чертежа.')
  sid='V-'+m+'-'+mode
  _,techname,aiq,whyai,model,rr,dif,auto,add,extraRisk=profile[mode]
  aiq=int(aiq);refs+=' '+rr;adv=cond;limits=lim+' '+limits
  if m in hard and mode!='FILE':dif=str(max(int(dif),3))
  data+='. Дополнительно нужны '+add+'.'
  risk=lim+' '+risk
  if mode=='ML' and 'F' not in st:st+='F'
 ai=aiq in (3,4,5)
 if aiq==2:whyai='Основная проверка воспроизводима по правилам. Можно отдельно испытать вариант «'+next(z[2]for z in alts[m] if int(profile[z[1]][2]) in (3,4,5))+'».'
 if org:refs=''
 refs=list(dict.fromkeys(refs.split()))
 rnd=mode in ['ML','OUT','CV','ASR','AG','OCR','RAG','SEM','NLP','JOB','SHIFT','ROUTE','MAP']
 grade='E' if org else 'D' if mode in ('API','AG','CV','ASR') or (m in hard and mode!='FILE') else 'C' if rnd or int(dif)>=3 or 'F' in st or m in ['R001','K022','K031','B001'] else 'B'
 tdocs=[techrefs[t]for t in refs]
 srcs=[{k:S[t][k]for k in ('title','url','source_id')}for t in r['sources'].split(',')]
 for a in srcs:a['id']=a.pop('source_id')
 doclinks=join((x['id']+' '+x['url']for x in tdocs),'\n')or 'Нет технической рекомендации.'
 deg=' · '.join(i+' '+codes[i] for i in st)
 gradeinfo=grade+' · '+grades[grade]
 levelinfo=dif+' · '+levels[int(dif)] if not org else 'Нет разработки'
 typ='Заключение' if org else 'Основной' if main else 'Альтернатива'
 anal=not org and (f in analytics or 'F' in st or mode in ('ML','OUT','MAP','ROUTE','JOB','SHIFT') or m in 'R037 R803 B007 K011 K056 B802 R068 B022 K046 R057'.split())
 related=[(recid,namebase)]+[('V-'+m+'-'+z[1],z[2])for z in alts[m]]
 other=join((s+' · '+nm for s,nm in related if s!=sid),'\n')or ('Разработка пока не обоснована.' if org else 'Отдельного сопоставимого варианта не выделено. Для проверки достаточно вручную разобрать один пример.')
 old='Из свидетельства. '+r['situation']+' '+r['response']+'\n'
 old+='Реконструкция для проверки. Участник процесса ('+r['actor']+') передаёт сведения в подразделение «'+r['department']+'». Точка риска — '+r['title']+'. Пробел в описании процесса — '+r['missing'].rstrip('.')+'.'
 who=role+' и руководитель направления «'+r['department']+'»'
 new=trig+'. Входные сведения — '+data.rstrip('.')+'. '+steps+' Итог — '+res[0].lower()+res[1:].rstrip('.')+'. Получатель — '+who+'.'
 if alt:new+=' Базовая проверка сохраняется. '+rawsteps
 direct=offer+' '+steps
 checks='Проверить ключ ('+key+'), единицы, дату и полноту. '+test if not org else test
 freq=trig+'. Данные обновлять перед каждой проверкой.'
 history=('Нужна история сопоставимых периодов с отметкой времени и исходом.' if 'F' in st or f in ['DEMAND','COST','SKILL','EVENT'] or ai else 'Достаточны текущая версия и связанные записи. Для сравнения эффекта сохранить прошлые периоды.')
 access='Выдать доступ только для чтения к нужным полям. Запись согласовать отдельно. '+history
 live=m in ('R051','B802','K015','R054','R061','R066','R804','B063') or mode in ('AG','API')
 api='Для рабочего обмена проверить события, идентификаторы, квитанции, доступ по ролям и повтор после сбоя.' if live else 'Для расчёта по файлу не нужен.'
 api+=' Для прямой связи проверить редакцию, тариф, права, доступные поля, лимиты и регион. Доступ не установлен.'
 file='Excel или CSV годятся для сверки и теста. Для оперативной реакции или обмена нужен доступ к источнику.' if live else 'Да, Excel или CSV с согласованной датой среза и единицами. Данные из писем можно сначала внести в форму.'
 if mode in ['CV','ASR','OCR','RAG','AG','NLP','SEM']:file+=' Для этой функции понадобится также исходный материал. '+add.capitalize()+'.'
 infra='Рабочая станция с защищённой папкой, резервной копией и журналом обновлений.' if int(dif)<=2 else 'Выделенный процесс, хранилище с доступом по ролям, резервное копирование и журнал ошибок.'
 if ai:infra+=' Для локальной модели замерить память и задержку на контрольной выборке.'
 infra+= {'R051':' Нужны датчики, канал тревоги и резерв питания.','R061':' Нужен терминал либо принтер в цехе.','B802':' Нужен независимый сбор показаний.'}.get(m,' Камера и стабильное освещение.' if mode=='CV' else ' Нужен разрешённый источник аудио.' if mode=='ASR' else ' Специальное оборудование на старте не предполагается.')
 conf=laws[r['country']]+' Ограничить доступ к договорам, ценам, контактам и сведениям о сотрудниках. Для проверки заменить идентификаторы.'
 if m in 'R018 K017 B024 K015 K026'.split():conf+=' Не передавать сведения о здоровье, детях или персональные записи клиентов в сторонние модели.'
 if mode in ('CV','ASR','AG','RAG'):conf+=' Уточнить основания записи, доступ к архиву и сроки удаления. Закрытые фрагменты исключить до поиска.'
 maxau=4 if ai or f in ('CAP','RISK','DEMAND','PLAN','SKILL') else 6 if f in ('CASE','TRACE','MATCH','DOC','EVENT','QC') else 5
 autonomy=auto+' · '+au[int(auto)]+'. Возможный предел '+str(maxau)+' · '+au[maxau].lower()+' только для внутренних операций. Расширение прав повышает риск тиражирования ошибки.'
 staff='Проверить исходную строку и отметить исход исключения. '+limits.split('. ')[0].rstrip('.')+'.'
 if org:staff=limits
 verify='На обезличенном примере. '+test
 remaining='Сохранить спорную запись отдельно, приостановить зависимое действие, передать ответственному с исходником. Исправление повторить без дубля.'
 riskAI=extraRisk if ai else 'В этом варианте модели нет.'
 measure='Сопоставить одинаковые по объёму и сезону периоды до и после. Показатель — '+metric[0].lower()+metric[1:].rstrip('.')+'. Проверить первичные записи и время разбора исключений.'
 whenfail='Обязательное условие — '+(special[m] if m in special else 'зафиксировать порядок обновления и владельца поля «'+key+'».')
 if m in special:whenfail=steps.split('. ')[-1]
 fail='Если '+role+' не получает журнал и не закрывает исключения, проверка теряет смысл'+'.'
 if ai:fail+=' Отключить модель, если по сравнению с основным способом растут пропуски или общая длительность проверки.'
 question='Запросить у владельца процесса пример и уточнить, как проверить следующие сведения. '+r['missing'].rstrip('.')+'. Кто утверждает исправления?'
 impl=join((q['title']for q in tdocs),', ') or 'Не применимо.'
 ev='Подтверждены отдельные операции. '+(tdocs[0]['scope'] if tdocs else 'Обоснования для автоматизации нет.')
 if org:ev=limits
 ex='Условный пример. '+ex
 faq='Проверить исходные данные и расчёт на отдельном примере. '+test
 altlabel='Выбран '+recid+' · '+namebase+'. '+why if alt else cond
 if org:altlabel=limits
 reason='Прямо меняется порядок выполнения. ' if st[0] in 'AB' else 'Сокращается время реакции или неопределённость. '
 if org:reason='Организационный шаг. '
 statuswhy=reason+offer+' '+limits
 before=b['Последствия']
 if eco[m]:before+='\n'+b['Исходные данные']+' · '+b['Рубли']
 use='Неприменимо к программному решению.'
 keep=lambda s:use if org else s
 values=[pid,b['Страна'],b['Отрасль'],b['Подотрасль'],b['Тип бизнеса'],r['department'],r['title'],r['situation'],r['quote'],before,r['local_grade']+' · эпизод. '+r['global_grade']+' · механизм.',b['Источники'],
 sid,n,offer,direct,reason+offer,keep('Проверяемая причина — '+cause.lower()+'. '+steps.split('. ')[0].rstrip('.')+'.'),('Цель — снизить риск повторения последствий. ' if not org else 'Обсудить с ответственным. ')+r['impact'],limits,deg,recid+' · '+namebase,other,altlabel,
 old,new,trig,data,data.rstrip('.')+'. '+keep(access),steps,checks,keep(calc+' '+(rawsteps if alt else steps)),res,who,freq,staff,limits,remaining if not org else limits,
 techname,str(aiq)+' · '+aini[aiq],whyai,model,keep(rawsteps if ai else steps),keep(calc if anal else 'Сводка расхождений и открытых проверок. Отдельная прогнозная модель не нужна.'),impl,keep(links+'. Фактический состав уточнить по образцу. '+data),keep(api),keep(file),keep(infra),keep('Да, на рабочих копиях. Для внешних источников проверить доступность выгрузки.'),keep('Условно, после проверки размещения и доступа. '+laws[r['country']]),keep(autonomy),
 res,'Основание для решения. '+limits,'Рабочий результат — '+res[0].lower()+res[1:]+'. '+staff,keep('При полных данных можно исключить '+gone+'.'),('Можно сократить '+less+'.'),risk,'Предмет контроля — '+cause.lower()+'. '+limits,'Цель — '+goal[f]+'. '+offer,metric,measure,ex,
 whenfail if not org else limits,('Проверить полноту и согласовать единицы. Контрольная связка — '+key+'. '+history if not org else data),keep('При неполной выгрузке результат может быть смещён. '+(extraRisk if alt else api)),limits,risk,riskAI,conf,faq,fail if not org else limits,question,
 levelinfo,impl,keep('Сопоставимый готовый аналог в данной компании не подтверждён.'),ev,doclinks,gradeinfo,keep(verify),keep(cc.get('base_id','')+' · '+cc.get('functions','')),keep(cc.get('adaptation',''))]
 assert len(values)==82 and all(str(i).strip()for i in values),(sid,len(values))
 d=dict(zip(fields,values))
 return dict(id=sid,mid=m,pid=pid,country=b['Страна'],industry=b['Отрасль'],subindustry=b['Подотрасль'],type=b['Тип бизнеса'],dept=r['department'],title=r['title'],problem=r['situation'],name=n,help=offer,steps=steps,result=res,limits=limits,metric=metric,example=ex,tech=techname,difficulty=dif,status=st,degree=deg,grade=grade,local=r['local_grade'],globalGrade=r['global_grade'],ai=ai,agent=mode=='AG',org=org,main=main,hidden=r['hidden']=='1',variant=typ,details=d,sources=srcs,refs=tdocs,mode=mode,base_id=cc.get('base_id',''),analytic=anal,why=statuswhy,choose=cond,test=test,urgency='Проверка условий' if grade=='B' else 'Проверка концепции' if not org else 'Повторный разбор',originalMechanism=r['global_title'],auto=auto,maximum=str(maxau)if not org else '0',benefit=adv,customer=goal[f])
allr=[build(m,z)for m in M for z in [None]+alts[m]]
main=[r for r in allr if r['main']]
solutions=[r for r in allr if not r['org']]
uns=[r for r in main if r['org']]
mx=keyed(main,'mid');sx=keyed(allr,'id')
def val(r,i):return r['details'][fields[i-1]]
if __name__=='__main__':
 print('cards',len(allr),'solutions',len(solutions),Counter(r['grade']for r in allr),Counter(r['status'][0]for r in main));print(Counter(c['category']for c in core))


