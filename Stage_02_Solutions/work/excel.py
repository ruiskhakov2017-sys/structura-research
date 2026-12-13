from model import *
def sheet(name,head,rr,fix=2,split=3):
 a=list(rr);assert len(a)>0 and all(len(x)==len(head)for x in a),name
 assert len(name)<=31
 return dict(name=name,rows=[head]+a,fix=fix,split=split)
def pick(rows,keys):
 return [[val(r,k)if isinstance(k,int) else r[k] for k in keys]for r in rows]
def view(name,rows,keys,head,fix=2,split=3):
 return sheet(name,head.split('|'),pick(rows,keys),fix,split)
def attr(name,rows,keys,head,fix=2,split=3):
 return sheet(name,head.split('|'),[[r[k]for k in keys.split()]for r in rows],fix,split)
def overview(c):
 return attr('УНИВЕРСАЛЬНЫЕ РЕШЕНИЯ',c,'base_id task category problem_count case_count industry_count role functions industries adaptation manifestations','Код|Что можно повторить|Класс|Проблем|Эпизодов|Отраслей|Пользователь|Общие функции|Отрасли|Что изменить|Связанные эпизоды')
def packages():
 return attr('КОМПЛЕКСНЫЕ ПРОДУКТЫ',prod,'product_id product role reason shared together sequence boundary manifestations','Код|Связка задач|Пользователь|Зачем объединять|Общие данные|Что работает вместе|Этапы запуска|Граница применения|Эпизоды')
def links(data,code,title):
 return sheet('Связь с исходными проблемами',['Код','ID эпизода','ID проблемы','Отрасль','Страна','Тип бизнеса','Исходная проблема','Нужные сведения','Связанные системы','Результат','Решение'],[[a[code],m,M[m]['problem_id'],mx[m]['industry'],mx[m]['country'],mx[m]['type'],mx[m]['title'],val(mx[m],28),val(mx[m],46),mx[m]['result'],mx[m]['id']]for a in data for m in a['manifestations'].split()])
def makespec():
 p=[sheet('ПРОБЛЕМА → РЕШЕНИЕ',brfields(1),[[r['pid'],r['industry'],r['type'],r['title'],r['problem'],r['help'],r['steps'],r['result'],r['degree'],r['limits'],val(r,40),val(r,74),r['country'],val(r,11),val(r,79),r['id']] for r in main],2,5),
 view('КРАТКИЙ КАТАЛОГ',main,['industry','type','title','help','result'],'|'.join(brfields(2)),2,3),
 view('ВСЕ ВАРИАНТЫ РЕШЕНИЙ',solutions,['id','mid','pid','title','variant','name','help','steps','result','benefit','limits','degree',40,74,79,49,71,'base_id'],'ID решения|Эпизод|ID проблемы|Исходная проблема|Выбор|Название|Предложение|Как работает|Что на выходе|Преимущество и условие выбора|Ограничения|Охват|Роль ИИ|Сложность|Обоснованность|Инфраструктура|Проверка|Основа',2,4)]
 for name,z in [('РЕШЕНИЯ С ИИ',[r for r in solutions if r['ai']]),('АВТОМАТИЗАЦИЯ БЕЗ ИИ',[r for r in solutions if not r['ai']]),('AI-АГЕНТЫ',[r for r in solutions if r['agent']])]:
  p.append(view(name,z,['id','mid','industry','title','help','tech','steps','result','choose',41,42,43,52,'limits','test',79],'Код|Эпизод|Отрасль|Исходная проблема|Что предлагаем|Технология|Как работает|Результат|Условия выбора|Роль ИИ|Модель или метод|Операции по правилам|Автономность|Что остаётся|Проверка|Достоверность',2,4))
 p.extend([view('АНАЛИТИКА И ПРОГНОЗИРОВАНИЕ',[r for r in solutions if r['analytic']],['id','mid','title','name',28,32,33,61,'limits',63],'Код|Эпизод|Проблема|Подход|Источники|Расчёт|Результат|Показатель|Ограничения|Пример'),
 view('СКРЫТЫЕ ПОТРЕБНОСТИ',[r for r in main if r['hidden']],['mid','industry','title','problem',18,'help','result','limits','id'],'Эпизод|Отрасль|Проблема|Ситуация|Что стоит проверить|Помощь|Результат|Границы|Код',1,4),
 overview([c for c in core if c['industry_count']>=2]),packages(),
 view('ЧАСТИЧНО РЕШАЕМЫЕ',[r for r in main if r['status'][0]in 'BC'],['mid','industry','title','degree','help','result','limits','test','id'],'Эпизод|Отрасль|Проблема|Степень решения|Предложение|Результат|Остаточный риск|Как проверить|Код'),
 view('НЕРЕШАЕМЫЕ ПРОБЛЕМЫ',uns,['mid','pid','industry','title','problem','degree','limits','help','test','id'],'Эпизод|ID проблемы|Отрасль|Проблема|Ситуация|Вывод|Почему нет технического решения|Организационный шаг|Что проверить|Код заключения',2,5),
 view('ТРЕБУЮТ ПРОВЕРКИ',solutions,['id','mid','title','urgency',79,'name','test',73,64,69],'Код|Эпизод|Проблема|Уровень проверки|Достоверность|Подход|Тест и ожидаемый результат|Что уточнить|Необходимые условия|Риск ИИ')])
 q=[]
 for name,s,e in [('A Исходная проблема',1,12),('B Решение',13,24),('C Процесс',25,38),('D Технологии',39,52),('E Польза',53,63),('F Ограничения',64,73),('G Реализуемость',74,82)]:
  q.append(sheet(name,['Код карточки','Эпизод']+fields[s-1:e],[[r['id'],r['mid']]+list(r['details'].values())[s-1:e]for r in allr],2,2))
 q.append(view('Указатель',allr,['id','mid','pid','title','name','variant','base_id','originalMechanism','degree','why','auto','maximum','customer'],'Код|Эпизод|Проблема|Название эпизода|Решение или заключение|Выбор|Основа|Исходный механизм|Статусы|Пояснение|Автономность|Предел|Цель для клиента или процесса'))
 q.append(attr('Технические источники',techrefs.values(),'id title scope url accessed','Код|Документ|Возможность и ограничение|URL|Дата обращения',1,2))
 u=[overview(core),attr('Перенос между отраслями',core,'base_id task category technology shared functions adaptation connections product templates problems types','Код|Задача|Класс|Технология|Модель данных|Общие функции|Что настроить|Источники по эпизодам|Единый продукт и ограничения|Варианты шаблонов|Проблемы|Типы бизнеса'),links(core,'base_id','task')]
 u[0]['name']='Классы применимости'
 x=[packages(),attr('Модули и ограничения',prod,'product_id product platform independent together sequence boundary problems industries types','Код|Продукт|Технологическая основа|Что работает отдельно|Что вместе|Этапы|Риск усложнения|Проблемы|Отрасли|Типы бизнеса'),links(prod,'product_id','product')]
 for k,a in [('01',p),('03',q),('04',u),('05',x)]:
  write(work/(k+'.json'),json.dumps(a,ensure_ascii=False))
  print(k,len(a),sum(len(s['rows'])for s in a))
if __name__=='__main__':makespec()

