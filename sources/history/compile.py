import os,csv,json,zipfile,collections,io,sys,hashlib,re
from pathlib import Path
src=Path('C:/Users/ruisk/Downloads')
paths=[src/('STRUCTURA_'+n+'.zip')for n in ['RF_166','Все_материалы (1)','II']]
book=src/'STRUCTURA_RF_166.xlsx'
prev=Path('STRUCTURA_Проверка')
D=json.loads((prev/'Данные/catalog.json').read_text(encoding="utf-8"))
from collections import Counter
out=Path('STRUCTURA_Решение')
cache=Path('_structura_review')
def txt(x):return (cache/x).read_text(encoding="utf-8-sig")
def load(x):return json.loads(txt(str(x)+'.json'))
def tab(x):return [dict(zip(load(x)[0],r))for r in load(x)[1:]]
a=load(1);m=load(3);g=load(6);w=load('a');items=D['items'];ar=Path('Структура_разбор_архива')

def mark(s):
 n=next(j for j,t in enumerate(load('names2'))if t.endswith('/18_STRUCTURA/'+s));return txt(f'2-{n}'+Path(s).suffix)
def ag(s):return list(csv.reader(open(ar/s,encoding='utf-8-sig'),delimiter=';'))

def csvv(f):return list(csv.DictReader(io.StringIO(txt(f+'.csv'))))
def old(j,i):
 x=items[str(j)];return 'П' if i in x['main'] else ('О' if x['wide'] else 'У') if i in x['sec'] else '?'
def new(j,i):return m[j][i+1]
inds=D['inds']

out.mkdir(exist_ok=True)
def dump(f,y): (out/f).write_text(y,encoding='utf-8-sig')
def csvout(n,h,ls):
 with (out/n).open('w',encoding='utf-8-sig',newline='')as f:
  cw=csv.writer(f,delimiter=';');cw.writerow(h.split('|'))
  for r in ls:
   assert len(r)==len(h.split('|')),(n,len(r),len(h.split('|')))
   cw.writerow(r)
def readrows(n):return [r.split('|')for r in txt(n+'.txt').strip().splitlines()]
verify=load('verif')
burl={x['url']:x for x in verify['sig']}
rfRefs={r[0]:r[1:]for r in load(0)[1:]}
agcodes={r[0]:r[1:4]for r in ag('02_Решения_156.csv')[1:]}
families=readrows('families')
special={int(j):t for j,*t in readrows('special')}
assert set(j for j in range(1,167) if a[j][2]=='проверить доработку')<=set(special)
heads={}
for si,*q in readrows('heads'):
 i=int(si);heads[i]={}
 for x in q:
  j,_,t=x.partition(' '); j=int(j)
  heads[i][j]=t or inds[si]['questions'][str(j)]
  assert new(j,i)=='П' and old(j,i)in 'ПУ' and j not in [126,137] and a[j][2][0]in 'пнв',(j,i)
assert len(heads)==32 and all(len(q)==3 for q in heads.values())
for i,s in enumerate(load(4)[1:],1):
 assert s[1]==inds[str(i)]['name']
 inds[str(i)]['gate']=s[6]
 inds[str(i)]['updated']=[[j,v]for j,v in heads[i].items()]
assert {x['id']for x in csvv('1-7553')}<={x['id']for x in csvv('2-63322')}
assert len({x['aid']for x in csvv('2-63322')})==428
assert len({x['aid']for x in csvv('1-7537')} & {x['aid']for x in csvv('2-63303')})==440
def sid(j):return f'S{j:03d}'
def ic(i):return f'I{i:02d}'
def fam(j):
 v=[k for k,x in enumerate(families)if str(j)in x[1].split()]
 assert len(v)==1
 return v[0]
def verify_cat():
 for j in range(1,167):
  assert a[j][0]==g[j][0]==m[j][0]==sid(j)==items[str(j)]['id']
  assert a[j][1]==items[str(j)]['title']
  for ix,ch in [(23,'П'),(24,'У')]:
   assert set(re.findall('I[0-9]{2}',a[j][ix]))=={ic(i)for i in range(1,33) if new(j,i)==ch}
  for k in a[j][25].split(' · '):assert k in rfRefs
  assert (not a[j][13])or sid(j)in burl[a[j][13]]['codes']
  assert a[j][2]==w['Каталог'][j][2] and m[j]==w['Матрица'][j] and g[j]==w['Пробелы'][j]
verify_cat()
def kind(j):
 if j in special:return special[j][0]
 return {'настроить':'Настройка','внедрить готовое':'Готовое решение','достаточно регламента':'Регламент','отложить':'Отложить'}[a[j][2]]
labels=['Начать с опта','Следующий тест','По запросу','Настройка','Готовое решение','Регламент','Отложить']
action=['Показать на учебном примере. До оценки проекта сравнить с действующим решением на закрытых операциях.','Второй этап интервью. Доработку оценивать после воспроизведения проблемы на данных.','Обсуждать при наличии профильного заказчика и конкретного примера. На главную не выносить.','Сначала настроить действующие инструменты и проверить исключение. Отдельно оценить оставшуюся ручную работу.','Начать с демонстрации поставщика. Отдельно оценить внедрение, интеграцию и обучение клиента.','Уточнить правила, владельца и форму входных данных. Проверить на нескольких реальных операциях без разработки.','Не публиковать как готовую услугу. Сохранить для пересмотра после подтверждения спроса, данных и условий.']
def tier(j,i):
 o=old(j,i);n=new(j,i)
 if n=='×':return '×'
 if kind(j)=='Отложить':return '—'if o=='?'and n=='?'else 'Стоп'
 if j in heads[i]:return '1'
 if o in 'ПУ'and n=='П':return '2'
 if o in 'ПУ'and n=='У':return '3'
 if o=='О'and n in 'ПУ':return '4'
 if o!='?'or n!='?':return '5'
 return '—'
places={'1':'Вопрос на странице','2':'Ещё по отрасли','3':'При наличии процесса','4':'Общая функция','5':'Только одна оценка','Стоп':'Отложено','×':'Другая логика','—':'Нет оснований'}
def quest(j,i):
 if j in heads[i]:return heads[i][j]
 if j==125 and str(i)in D['adapt']:return D['adapt'][str(i)][0]
 for v in a[j][20:22]:
  if v.startswith(ic(i)+' ') and ' · 'in v:return v.split(' · ',1)[1]
 if str(j) in inds[str(i)]['questions']:return inds[str(i)]['questions'][str(j)]
 return a[j][1]
def compare(j):
 prevCode=items[str(j)]['status']; rf=a[j][2]
 if j in special:return special[j][3]
 if rf=='отложить':
  return 'Внешняя оценка предлагает паузу. Раньше функция рассматривалась в составе предложения. Для возврата требуется конкретный заказчик, понятный способ получения данных и проверка альтернативы.' if prevCode in 'БМТ'else 'Условий для самостоятельного предложения пока недостаточно. Пересмотреть вместе с профильным заказчиком.'
 if rf=='достаточно регламента':return 'Начать с процедуры и контрольного примера. '+('Первоначальную гипотезу о проекте снимаю до замера повторяемых потерь.'if prevCode=='Т'else 'Если сотрудник получает тот же результат без системы, ограничиться шаблоном и инструкцией.')
 if rf=='внедрить готовое':return 'Есть путь через поставщика. Сравнить стоимость внедрения и готового модуля на одинаковом объёме. Выделить оплату настройки отдельно от лицензий.'
 if prevCode=='Б':return 'Оба разбора ведут к существующей функции. Показать её в конфигурации клиента и измерить время после настройки.'
 if prevCode=='М':return 'Оставить как часть настройки основного процесса. Измерять эффект один раз по конечной операции.'
 if prevCode=='У':return 'Начинать с проверки специальных условий и доступности данных. Даже при положительном ответе сначала попробовать настройку.'
 return 'Первоначально требовался тест на данных. Проверку начинаем со штатной настройки. Продолжать при подтверждённом расхождении и достаточном объёме.'
results=[]
for j in range(1,167):
 x=items[str(j)];r=a[j];sg=burl.get(r[13]);p=special.get(j);v=kind(j);k=fam(j)
 ags=list(dict.fromkeys(x['roots'].split(', ')))
 flags=[agcodes[key][2] for key in ags]
 head=[i for i in heads if j in heads[i]]
 reason=compare(j)
 title=p[1]if p else r[5]
 step=p[2]if p else x['crit']
 results.append(dict(j=j,id=sid(j),name=r[1],v=v,topic=D['topics'][x['topic']],fam=k,head=head,old=D['smap'][x['status']],oldcrit=x['crit'],prior=x['level'],priorRefs=[D['sources'][p]for p in x['sources']],rf=r[2],rflevel=r[11],buyer=r[4],industry=r[3],result=title,why=reason,step=step,cheap=r[8],premium=r[9],stop=r[10],exception=r[7],inputs=r[6],signal=g[j][3],bi=sg['i'] if sg else -1,rfRefs=r[25].split(' · '),support=r[17],known=r[16],gap=g[j][6],raw=[D['raw'][ln] for ln in x['lines']],codes=ags,oldtags=flags,first=x['ref'],grade={i:tier(j,i)for i in heads},cases={i:quest(j,i)for i in heads if tier(j,i)not in ['—','×']and quest(j,i)!=r[1]},oldmap=''.join(old(j,i)for i in heads),rfmap=''.join(new(j,i)for i in heads),extra=x['search'],refs=[o for o in verify['alt']if j in o['ids']]))
tot=Counter(z['v']for z in results);cross=Counter(tier(j,i)for i in heads for j in range(1,167))
print(tot,cross,Counter(y for z in results for y in z['oldtags']))
print('direct',sum(sum(v in ('1','2')for v in z['grade'].values())>=2 for z in results),'conditional',sum(sum(v in ('1','2','3')for v in z['grade'].values())>=2 for z in results))
models=[]
volumes={r[0]:r[2:4]for r in w['Нагрузка'][1:]}
for ind,r in enumerate(w['Условия'][1:],2):
 t0=r[0];title=r[1];r0=sum(r[2:5]);monthly=r[5]+r[7]+r[8];annual=r[6];mins=r[9];q,c=volumes[t0];fee=q*c*mins/60
 total=[int(r0+n*(monthly+fee)+annual*n/12)for n in [12,24]]
 models.append(dict(id=t0,title=title,initial=r0,fixed=monthly,annual=annual,mins=mins,num=q,hour=c,base=total,desc=r[10],row=ind))
assert [x['base'][1]for x in models]==[432000,240000,311000,337000,336000,285600,256000,276400,60000,62500,110600,100560,243760,96000,50400,301000,254000,288000]
csvout('01_Решения_166.csv','Код|Сценарий|Решение|Группа|Что получает клиент|Кто принимает|Какие данные нужны|Что проверить|Простой путь|Условие доработки|Когда отказаться|Почему|Коды строк исходника|Коды журнала исходных строк|Первый разбор|Независимая оценка|Глубина|Наблюдение покупателя|Ссылка|При повторном просмотре|Публичные материалы РФ|Ссылки из предыдущего разбора',[[x['id'],x['name'],x['v'],families[x['fam']][0],x['result'],x['buyer'],x['inputs'],x['step'],x['cheap'],x['premium'],x['stop'],x['why'],', '.join(z[0]for z in x['raw']),', '.join(x['codes']),x['old'],x['rf'],x['rflevel'],x['signal'],a[x['j']][13],verify['sig'][x['bi']]['note']if x['bi']>=0 else '',', '.join(x['rfRefs']), ' '.join(r['url']for r in x['priorRefs'])]for x in results])
csvout('02_Вопросы_для_32_отраслей.csv','Отрасль|Очередь|Сценарий|Формулировка|Что предлагаем|Граница обещания',[[inds[str(i)]['name'],n,sid(j),q,kind(j),a[j][10]]for i in heads for n,(j,q)in enumerate(heads[i].items(),1)])
csvout('03_Матрица_166х32.csv','Код|Сценарий|Решение|'+'|'.join(y['name']for y in inds.values()),[[x['id'],x['name'],x['v']]+[places[t] for t in x['grade'].values()]for x in results])
csvout('04_Сверка_5312_связей.csv','Код|Отрасль|Первый разбор|Внешняя оценка|Показ|Вопрос или задача',[[sid(j),inds[str(i)]['name'],old(j,i),new(j,i),places[tier(j,i)],quest(j,i) if tier(j,i)not in ['—','×','Стоп'] else '']for j in range(1,167)for i in heads])
csvout('05_Запросы_24.csv','Дата|Сценарии|Сумма из объявления или условие|Ограничение|Источник',[[z['date'],', '.join(z['codes']),z['budget'],z['note'],z['url']]for z in verify['sig']])
csvout('06_Альтернативы_перепроверка.csv','Сценарии|Поставщик|Доступно по описанию, выводы и границы|Ссылка|Дата',[[', '.join(sid(j)for j in z['ids']),z['label'],z['fact'],z['url'],'12.12.2026']for z in verify['alt']])
csvout('07_Группы_услуг.csv','Группа|Коды|Что проверить|Принцип приёмки',[[n,', '.join(sid(int(j)) for j in codes.split()),r,c]for n,codes,r,c in families])
csvout('08_Источники_РФ_из_проверки.csv','|'.join(load(0)[0]),load(0)[1:])
csvout('09_Отбор_по_исходным_строкам.csv','Строка|Раздел|Сценарии|Коды S|Контекст Antigravity, заявления требуют проверки',[[q,b,len(sel),', '.join(sel),t]for q,b,t in D['raw'].values() if (sel:=[x['id']for x in results if q in [y[0] for y in x['raw']]])])
data=dict(rows=results,inds=inds,families=families,labels=labels,action=action,places=places,counts=tot,cross=cross,signals=verify['sig'],ref=rfRefs,models=models,adapt=D['adapt'])
(out/'Каталог.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
if (cache/'index.txt').exists():
 (out/'Открыть.html').write_text(txt('index.txt').replace('@@DATA@@',json.dumps(data,ensure_ascii=False).replace('</','<\\/')),encoding='utf-8')
