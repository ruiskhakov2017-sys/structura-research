from model import *
def detail(r):
 return dict(solution_id=r['id'],manifestation_id=r['mid'],problem_id=r['pid'],base_id=r['base_id'],main=int(r['main']),decision_only=int(r['org']),technology_id=r['mode'],status=r['status'],feasibility=r['grade'],is_ai=int(r['ai']),agent=int(r['agent']),analytics=int(r['analytic']),complexity=r['difficulty'],autonomy=r['auto'],maximum=r['maximum'],justification=r['why'],test=r['test'],customer=r['customer'],**r['details'])
def combine(rr,method):
 return {n:len(set(r[k]for r in rr if method(r)))for n,k in [('problems','pid'),('episodes','mid'),('variants','id')]}
def summarize():
 rr=[]
 def add(t,z,fn=lambda r:True):rr.append(dict(category=t,**combine(z,fn)))
 add('Вся база',main)
 for k in 'ABCDEFGHIJKL':add(k+' '+codes[k],main,lambda r:k in r['status'])
 add('Существенное или частичное',main,lambda r:r['status'][0]in 'BC')
 add('Без рекомендации разработки',uns)
 add('Все технические варианты',solutions)
 add('Обычная автоматизация',solutions,lambda r:not r['ai'])
 for k,n in [('ai','Варианты с ИИ'),('agent','ИИ-агенты'),('analytic','Аналитика и планирование')]:add(n,solutions,lambda r:r[k])
 add('Скрытые аспекты',main,lambda r:r['hidden'])
 add('Прогнозная функция',solutions,lambda r:'F'in r['status'])
 add('Требуют исследования или доступа',solutions,lambda r:r['grade'] in 'CD')
 for a in 'BCD':add(a+' '+grades[a],solutions,lambda r:r['grade']==a)
 return rr
def questions(r):
 m=r['mid'];st=r['status'];f=g[m][1]
 q=['Да при условиях' if 'A' in st else 'Нет в этих границах','Да, есть устранимая часть' if st[0]in 'ABC' else 'Не установлено','Да, в пределах правила' if 'D'in st else 'Возможно после решения человека' if f in ('RISK','PLAN','QC','SKILL','STOCK','CAP','DOC','LOAD') else 'Не доказано','Да' if 'E'in st else 'Не установлено','Да, до события' if 'E'in st or 'F'in st else 'При обнаружении отклонения' if 'H'in st else 'Только при пересмотре','Сценарно или по истории' if 'F'in st else 'Нет обоснования прогноза','Потенциально, нужен замер' if f in analytics|{'RISK','QC','MATCH','TRACE','EVENT'} else 'Косвенно, проверить связь с расходом','Да, после ввода данных' if f not in ('SKILL','PLAN','CAP','QC') else 'Неясно, замерить труд на сбор','Да, при обязательной проверке' if f in ('DOC','CASE','MATCH','TRACE','QC','RISK','EVENT','STOCK','LOAD') else 'Только в расчёте','Да, при ведении журнала' if 'H'in st else 'Для сравнения вариантов','Да, если нет такой сводки','Да, выбор варианта' if 'G'in st else 'Косвенно, через факты','По закрытию и повторной сверке' if f in ('CASE','TRACE','QC','MATCH','DOC','EVENT','DEBT','SKILL','LOAD') else 'Сравнить с фактом позднее','Следы для проверки причины' if f in ('TRACE','MATCH','COST','UNIT','DEMAND','QC','DEBT','DOC') else 'Причину устанавливает человек','В пределах обязательной проверки' if 'D'in st or 'A'in st else 'Возможен только контроль повтора' if 'H'in st else 'Не установлено']
 if r['org']:q=[('Недостаточно данных' if st=='L' else 'Не обосновано для технологии')]*15
 return dict(manifestation_id=m,problem_id=r['pid'],**{'q%02d'%(j+1):x for j,x in enumerate(q)},explanation=r['why'],method=r['steps'],measure=r['metric'])
def critique(r):
 m=r['mid']
 return dict(solution_id=r['id'],q01=r['title']+' → '+r['help'],q02=r['why'],q03=r['steps'],q04=val(r,77),q05='Запросить образец. '+val(r,28),q06=val(r,47),q07=val(r,41)+' '+val(r,69),q08=r['limits'],q09='Сначала разобрать один случай вручную по тому же правилу.' if r['main'] else 'Контрольный вариант — '+mx[m]['id']+' · '+mx[m]['help'],q10=val(r,68),q11=r['result'],q12=r['test'],q13=val(r,62),q14=val(r,73),decision=r['urgency'],condition=r['choose'])
def save():
 tables={}
 def put(n,arr):
  tables[n]=list(arr);output(db/(n+'.csv'),tables[n])
 put('original_problems',orig.values())
 put('mechanisms',P.values())
 put('solutions',map(detail,allr))
 put('problem_solution_mapping',[dict(problem_id=r['pid'],manifestation_id=r['mid'],solution_id=r['id'],kind=r['variant'],base_id=r['base_id'],status=r['status'],decision_only=int(r['org']))for r in allr])
 put('alternative_solutions',[dict(solution_id=r['id'],recommended=mx[r['mid']]['id'],manifestation_id=r['mid'],problem_id=r['pid'],variant=r['name'],why=r['choose'],limits=r['limits'],test=r['test'])for r in allr if not r['main']])
 put('technical_sources',techrefs.values())
 put('solution_evidence',[dict(solution_id=r['id'],reference_id=t['id'],supports=t['scope'],grade=r['grade'],test=r['test'])for r in solutions for t in r['refs']])
 put('unresolved_problems',[dict(manifestation_id=r['mid'],problem_id=r['pid'],conclusion_id=r['id'],title=r['title'],country=r['country'],status=r['degree'],reason=r['limits'],next_step=r['help'],check=r['test'])for r in uns])
 put('technologies',[dict(technology_id=k,name=v[1],role=v[5] if k in fam else v[3],source_ids=v[10]if k in fam else v[5],risk=v[6]if k in fam else v[-1])for k,v in {**fam,**profile}.items()])
 put('base_solutions',core)
 put('universal_solutions',[c for c in core if c['industry_count']>=2])
 put('reusable_components',[dict(component_id='C'+c['base_id'][1:],base_id=c['base_id'],operation=c['functions'],shared=c['shared'],adjust=c['adaptation'],interfaces=c['connections'],templates=c['templates'])for c in core])
 put('complex_products',prod)
 put('product_mapping',[dict(product_id=c['product_id'],manifestation_id=m,problem_id=M[m]['problem_id'],solution_id=mx[m]['id'],base_id=mx[m]['base_id'])for c in prod for m in c['manifestations'].split()])
 put('hypotheses_checks',[dict(**h,linked_conclusion=mx[h['manifestation_id']]['id'],decision='Проверить отдельно. Гипотеза не служит доказательством и не добавляет наблюдений.') for h in H])
 put('questions_15',map(questions,main));put('review_14',map(critique,allr));put('summary',summarize())
 put('case_sources',[dict(manifestation_id=r['mid'],source_id=t['id'],url=t['url'])for r in main for t in r['sources']])
 put('sources',S.values());put('problem_economics',inp('problem_economics'));put('problem_scores',inp('problem_scores'))
 write(db/'solutions.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in allr))
 write('02_Каталог_проблем_и_решений.html',read(work/'catalog.html').replace('__DATA__',json.dumps(allr,ensure_ascii=False).replace('<',r'\u003c')))
 con=sqlite3.connect(':memory:');con.execute('pragma foreign_keys=on')
 pk=dict(original_problems='manifestation_id',mechanisms='problem_id',solutions='solution_id',technical_sources='id',base_solutions='base_id',complex_products='product_id',sources='source_id',technologies='technology_id',review_14='solution_id',questions_15='manifestation_id',problem_solution_mapping='solution_id',alternative_solutions='solution_id')
 fk=dict(problem_id='mechanisms',manifestation_id='original_problems',solution_id='solutions',recommended='solutions',linked_conclusion='solutions',conclusion_id='solutions',technology_id='technologies',reference_id='technical_sources',base_id='base_solutions',product_id='complex_products',source_id='sources')
 for n in ('mechanisms','sources','technologies','technical_sources','base_solutions','complex_products','original_problems','solutions',*[n for n in tables if n not in ['mechanisms','sources','technologies','technical_sources','base_solutions','complex_products','original_problems','solutions']]):
  arr=tables[n];cols=list(arr[0]);spec=[]
  for k in cols:
   t='"'+k+'" '+('INTEGER'if type(arr[0][k])==int else 'TEXT')
   if k==pk.get(n):t+=' PRIMARY KEY'
   if k in fk and fk[k]!=n:t+=' REFERENCES '+fk[k]+'('+pk[fk[k]]+')'
   spec.append(t)
  con.execute('CREATE TABLE '+n+'('+','.join(spec)+')')
  con.executemany('INSERT INTO '+n+' VALUES('+','.join('?'for _ in cols)+')',[[None if x=='base_id' and not r[x] else r[x] for x in cols]for r in arr])
 con.execute('create view technical_variants as select * from solutions where decision_only=0')
 con.execute('create view primary_cases as select * from solutions where main=1')
 assert con.execute('pragma foreign_key_check').fetchall()==[]
 con.commit()
 with sqlite3.connect(str(db/'solutions.sqlite'))as dest:con.backup(dest)
 con.close()
 progress('Каталог, карта связей и база данных собраны')
 for r in summarize():print(*r.values())
if __name__=='__main__':save()
