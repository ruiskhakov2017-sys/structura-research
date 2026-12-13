from pathlib import Path
import csv,re,io,os,json,zipfile,collections
D=Path('Структура_разбор_архива')
T=Path('STRUCTURA_Проверка')
P=Path('SME1/03_Database')
def readcsv(name,sep=';'):return list(csv.reader(open(name,encoding='utf-8-sig'),delimiter=sep))
cat=readcsv(D/'01_Каталог_95.csv')[1:]
reg=readcsv(D/'02_Решения_156.csv')[1:]
d=T/'Данные'
def rd(f):return [t.split('|')for t in (d/(f+'.txt')).read_text(encoding="utf-8").splitlines()]
a=rd('сценарии')
b=rd('отрасли')
c=rd('источники')
e=rd('дополнения')
import html,sys
for idx,k,t,f,url in rd('доп_источники'):
 c.append([k,t,f,url])
 n=a[int(idx)-1]
 n[3]=(n[3].replace('-','')+' '+k).strip()
def ident(i):return 'S%03d'%int(i)
def ico(i):return 'I%02d'%int(i)
def tab(n,h,vals):
 with (T/(n+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,delimiter=';');w.writerow(h.split('|'));w.writerows(vals)
smap=dict(П='Первая проверка',Т='Проверить на данных',Б='Начать с готового',М='Включить в проект',У='Уточнить условия',Х='Отложить')
topics=dict(П='Производство и качество',С='Продажи и клиенты',З='Закупки и остатки',Д='Документы и договоры',О='Сервис и исполнение',К='Команда и смены',Л='Доставка и логистика',И='ИТ и обмен данными',Ф='Деньги и маржа')
rr={x[-2]:x for x in cat}
ss={k:dict(id='E%03d'%i,title=t,fact=f,url=url)for i,(k,t,f,url)in enumerate(c,1)}
aa={x[0]:x for x in reg}
raw=readcsv(D/'03_Исходные_списки.csv')[1:]
extras={re.match(r'^(\d+)\.',x[3])[1]:x[3] for x in raw if x[0].startswith('02 ') and re.match(r'^\d+\.',x[3])}
def refs(x):return []if x=='-'else x.split()
def links(x):return ', '.join(ss[t]['id']for t in x)
def clean(y):return re.sub(r'[*\x60]','',y).split(' — ✅')[0].split(' — ⚠')[0].strip()
src0={x[0]:x for x in readcsv(P/'sources.csv',',')[1:]}
prob={x[0]:x for x in readcsv(P/'problem_manifestations.csv',',')[1:]}
ind0=readcsv(P/'industries.csv',',')[1:]
types=readcsv(P/'business_types.csv',',')[1:]
test={int(n):dict(order=int(order),name=nme,key=key,ask=q,base=bs,sample=sample,plan=pl,metric=metric,stop=stop,proof=refs(pr)) for n,order,nme,key,q,bs,sample,pl,metric,stop,pr in rd('проверки')}
adapt={int(i):[t,f]for i,t,f in rd('закупки')}
inds={}
cases=set()
for i,((g,case,*questions),r) in enumerate(zip(b,ind0),1):
 codes=case.split()
 assert all(prob[x][4]==r[0]for x in codes)
 cases.update(codes)
 inds[i]=dict(code=r[0],name=r[1],group=g,words=[x[3] for x in types if x[2]==r[0]],context=r[2],metric=r[5],order=[int(y.split()[0])for y in questions],questions={int(y.split(' ',1)[0]):y.split(' ',1)[1]for y in questions},cases=codes)
for v in test.values():cases.update(v['proof'])
proof={k:dict(t=prob[k][8],text=prob[k][11],ids=[dict(id=j,url=src0[j][1],title=src0[j][2],date=src0[j][4]) for j in re.split(r'[, ]+',prob[k][19]) if j in src0])for k in sorted(cases)}
direct=set(map(int,'2 6 9 11 14 15 17 20 25 27 30 31 33 37 39 42 46 48 50 51 55 56 58 59 60 61 64 69 72 76 77 78 79 81 82 83 84 86 87 88 91 95 96 97 98 101 103 105 106 109 110 114 121 122 125 127 130 132 136 140 143 144 146 147 153 158 159 161 38 40 71 111 117 137'.split()))
masks={125:'№78, №69, №76',96:'Н-29',31:'№24',42:'Н-13.2 и адаптация для СТО',49:'Н-12 и №62',12:'В3-02',1:'№1, №2, №3, №5',69:'Н-24'}
more={125:'остаток остатки продажи дозаказ закупка что выгоднее купить деньги ассортимент подсказка закупщику оборачиваемость куда вложить запасы',31:'отток продажи корзина постоянные клиенты',96:'счета невыписанные забытые невыставленные счета',12:'маржинальность удорожание рентабельность материала',42:'дополнительные работы услуги'}
items={}
for j,(ln,status,title,src,mapstr,crit) in enumerate(a,1):
 lines=ln.split()
 x,y=(mapstr+';').split(';')[:2]
 main=list(map(int,x.split()))
 sec=[k for k in inds if k not in main]if y=='*'else list(map(int,y.split()))
 head=[i for i in inds if j in inds[i]['questions']]
 assert all(i in main+sec for i in head) and set(main).isdisjoint(sec) and set(main+sec)<=set(inds)
 rel=refs(src)
 ev='Только ориентир'if j in [70,75,126,139,150,166,54,94,152,156,162,165]else 'Есть прямое пересечение'if j in direct else 'Смежная функция или пример' if rel else 'Нет опорного сравнения'
 assert rel or j not in direct
 roots=', '.join(dict.fromkeys(k for row in lines for k in rr[row][5].split(', ')))
 orig=[rr[l][0] for l in lines]
 items[j]=dict(id=ident(j),lines=lines,orig=orig,roots=roots,ref=masks.get(j,roots),title=title,status=status[0],topic=status[1],sources=rel,level=ev,main=main,sec=sec,head=head,wide=y=='*',crit=crit,search=more.get(j,''))
assert len(inds)==32 and len(items)==166
assert set(inds[i]['code'] for i in inds)=={x[2] for x in types}
assert set(adapt)==set(items[125]['main']+items[125]['sec'])
assert set(rr)==set(l for x in items.values()for l in x['lines'])
def sector(x):return ', '.join(inds[i]['name']for i in x)
def rank(j,i):
 x=items[j]
 if i in x['head']:return '1 Вопрос отрасли'
 if i in x['main']:return '2 По профилю'
 if i in x['sec']:return '4 Общая функция'if x['wide']else '3 При условии'
 return ''
def qtext(j,i):return inds[i]['questions'].get(j,adapt[i][0]if j==125 and i in adapt else items[j]['title'])
def trace(j):return ', '.join(items[j]['orig'])
def status(j):return smap[items[j]['status']]
def title(j):return items[j]['title']
def getC(r):return ', '.join(ident(j)for j,x in items.items()if r in x['lines'])
out=[]
for k,ss0,sref,why in e:
 key='№'+k if k.isdigit() else k
 t=clean(aa[key][5].split(' — ')[0].lstrip('- ')) if key in aa else clean(extras[k])
 out.append(dict(id=key,title=t,group='Отсев в журнале' if k.startswith('Н')or int(k)<63 else 'Только по запросу' if k=='63'else 'Общий список файла 49',status=smap[ss0],refs=refs(sref),why=why))
assert {x[0] for x in reg}=={v for x in rr.values()for v in x[5].split(', ')}|{x['id']for x in out if x['group']!='Общий список файла 49'}
tab('01_Вопросы_32_отраслей','Раздел|Отрасль|Исходный профиль|Порядок|Вопрос клиента|Сценарий|Решение|Условие и проверка|Примеры в отрасли, не доказательство спроса',[[r['group'],r['name'],r['context'],p,t,ident(j),status(j),items[j]['crit'],', '.join(r['cases'])]for i,r in inds.items() for p,(j,t)in enumerate(r['questions'].items(),1)])
tab('02_Реестр_166','Код|Задача|Сценарий|Рекомендация|Связь с аналогом|Что проверить|Строки части А|Коды исходных строк, включая соседние функции|Ориентир|Сравнения|Вопрос отрасли|По профилю|При условии',[[ident(j),topics[x['topic']],x['title'],status(j),x['level'],x['crit'],trace(j),x['roots'],x['ref'],links(x['sources']),sector(x['head']),sector(x['main']),sector(x['sec'])]for j,x in items.items()])
tab('03_Матрица_166x32','Код|Сценарий|Рекомендация|'+'|'.join(y['name']for y in inds.values()),[[ident(j),x['title'],status(j)]+[rank(j,i)for i in inds]for j,x in items.items()])
tab('04_Где_показывать','Отрасль|Место|Сценарий|Формулировка|Отбор|Условие проверки|Данные для закупок|Гипотеза, спрос не установлен',[[y['name'],rank(j,i),ident(j),qtext(j,i),status(j),items[j]['crit'],adapt[i][1] if j==125 else '', 'Не показывать' if x['status']=='Х' else 'После проверки' if x['status']=='У' else 'Отдельный проект не предлагать' if x['status'] in 'БМ' else 'Для интервью'] for i,y in inds.items() for j,x in items.items() if rank(j,i)])
tab('05_Сопоставление_95','Часть А|Строка 01|Исходный раздел|Коды всей строки|Сценарии|Оригинал',[[x[0],k,x[1],x[5],getC(k),x[-1]]for k,x in rr.items()])
tab('06_Альтернативы','Код|Источник|Что подтверждает или описывает|URL|Когда изучено|Где использовано',[[x['id'],x['title'],x['fact'],x['url'],'12.12.2026',', '.join([ident(j)for j,v in items.items()if k in v['sources']]+[r['id'] for r in out if k in r['refs']])]for k,x in ss.items()])
tab('07_Отсев_и_дополнения','Код|Группа|Заголовок|Решение|Что делать|Сравнения',[[v['id'],v['group'],v['title'],v['status'],v['why'],links(v['refs'])]for v in out])
tab('08_Проверки_и_стоп_условия','Сценарий|Очередь|Название|Код|Кого спросить|Альтернатива|Данные|Порядок|Метрика|Когда остановить|Контекст',[[ident(j),*list(t.values())[:-1],', '.join(t['proof'])]for j,t in test.items()])
tab('09_Наблюдения_первого_этапа','ID|Заголовок|Ситуация|Источник|Дата в базе|URL из первой базы|Повторное открытие',[[k,x['t'],x['text'],u['title'],u['date'],u['url'],'Сверена часть текста'if u['id']in ['RU020','RU024','RU055','RU057']else 'Только данные первого этапа']for k,x in proof.items() for u in x['ids']])
tab('10_Словарь_поиска_234','Код|Как может искать посетитель|Отрасль|Раздел',[[r[0],r[3],inds[int(r[2][1:])]['name'],inds[int(r[2][1:])]['group']]for r in types])
tab('11_Дозаказ_по_отраслям','Отрасль|Вопрос|Что понадобится',[[inds[i]['name'],*v]for i,v in adapt.items()])
stats=dict(pairs=sum(len(x['main'])+len(x['sec']) for x in items.values()),multi=sum(len(x['main']+x['sec'])>1 for x in items.values()),classes=dict(collections.Counter(x['level'] for x in items.values())),proof=len(proof),narrow=sum(len(x['main'])>1 for x in items.values()))
print(stats)
data=dict(items=items,inds=inds,sources=ss,tests=test,extra=out,proof=proof,adapt=adapt,raw={k:[x[0],x[1],clean(x[-1])]for k,x in rr.items()},smap=smap,topics=topics,stats=stats)
(d/'catalog.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
if (d/'view.html').exists():
 (T/'Открыть.html').write_text((d/'view.html').read_text(encoding='utf-8').replace('@@DATA@@',json.dumps(data,ensure_ascii=False).replace('</','<\\/')),encoding='utf-8')
