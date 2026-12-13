from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1])
def fix(f,old,new):
 p=Path('work/'+f)
 s=p.read_text('utf-8-sig')
 assert old in s,old
 p.write_text(s.replace(old,new),encoding='utf-8')
fix('book.mjs','*1.17 + 4,h.length+5)))','*1.17 + 4),h.length+5))')
fix('book.mjs',"['=J'+k+'/K'+k]","['=IFERROR(J'+k+'/K'+k+',\"n.a.\")']")
fix('xcheck.py','[sys.executable,str(sk/(fname+',"""[sys.executable,'-c','import os,sys,runpy;os.fchmod=getattr(os,"fchmod",lambda f,m:None);sys.path.insert(0,os.path.dirname(sys.argv[1]));sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name="__main__")',str(sk/(fname+""")
fix('views.py','{k:v for k,v in scoremap',"{dict(priority='Индекс',weight_used='Вес из 100').get(k,k):v for k,v in scoremap")
fix('data.py',"if m=='R055':period='2023 год'","if m=='R055':period='2023 год'\n if m=='R029':note='Подрядчик сообщил о льготной цене за весь проект. Доля отдельной задачи неизвестна'") 
fix('data.py',"if m=='R029':a['response']", "if m in ['R029','R066']:a['awareness']='-'\n if m=='R029':a['response']")
fix('core.py',"D · модель отрасли для проверки","D. Модель отрасли для проверки")
fix('data.py',"if m=='R007':a['sources']='RU006,RU005'","if m=='R007':a['sources']='RU006,RU005'")
fix('data.py',"B015 B016 B017","B015 B016 B017")
fix('data.py',"if r['published']=='-'","if r['published']=='-'")
fix('data.py',"tables=dict(industries","""scenario=[]
for j,level in enumerate(['Нижний','Базовый','Верхний']):
 for m,qty,days,rates,unit,comment in [('R015',6000000,60,[.10,.20,.30],'годовая ставка','Замещение 100% долга на 60 дней. Ставки условные. Без кредита денежный расход может быть нулевым.'),('K011',1,[12,13.5,15][j],[332259/160]*3,'KZT за час','Один водитель, 160 ч в месяце условно. Медиана X14 вместо ставки водителя. Не весь простой оплачивается как труд.'),('R057',1,[4,4.5,5][j],[73871/160]*3,'RUB за час','Один исполнитель, 160 ч за месяц условно. Медиана X12, без взносов. Число сводок в месяц неизвестно.')]:
  cc='KZT' if m=='K011' else 'RUB'
  amount=qty*days*rates[j]/(365 if m=='R015' else 1)
  scenario.append(dict(scenario_id=m+str(j),manifestation_id=m,scenario=level,amount=round(amount,2),currency=cc,rub=round(amount*rate[cc],2),base=qty,duration=days,coefficient=rates[j],unit=unit,formula='база × дни × ставка / 365' if m=='R015' else 'люди × часы × стоимость часа',assumption=comment,source_ids=ms[m]['sources']+{'R015':'','K011':',X14,X07','R057':',X12'}[m]))
tables=dict(industries""")
fix('data.py','hypotheses=hyp,coverage=cov','hypotheses=hyp,coverage=cov,scenarios=scenario')
fix('views.py',"sheet('Финансовые потери','Потери, риски, долг и текущие затраты',view(econ,", """sheet('Финансовые потери','Потери, риски, долг и текущие затраты',view(econ+[dict(manifestation_id=x['manifestation_id'],category='Сценарий. '+x['scenario'],period='эпизод',currency=x['currency'],low=x['amount'],high=x['amount'],rub_per_unit=rate[x['currency']],rub_low=round(x['amount']*rate[x['currency']],2),rub_high=round(x['amount']*rate[x['currency']],2),basis=x['assumption'],country=ms[x['manifestation_id']]['country'],sources=x['source_ids'],problem_id=ms[x['manifestation_id']]['problem_id']) for x in scenario],""")
