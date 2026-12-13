from crawl import *
from collections import Counter,defaultdict
d=get(Path('work/pack.json'))
F=d['marketing_findings'];M={r['id']:r for r in F}
probes=list(csv.DictReader((db/'interaction_checks.csv').open(encoding='utf-8-sig')))
def readRec():
 result=[]
 for i,s in enumerate(Path('work/recommend.txt').read_text('utf8').splitlines(),1):
  question,idea,body,ids=s.split('|')
  refs=ids.split()
  result.append(dict(id=f'R{i:02}',question=question,idea=idea,body=body,refs=ids,url=M[refs[0]]['url'],also=' '.join(M[n]['url'] for n in refs[1:])))
 return result
rec=readRec()
def makeTab(name,heads,widths,data,fields=None):
 names=heads.split('|') if isinstance(heads,str) else heads
 rows=[[r.get(k,'') for k in fields.split()] for r in data] if fields else list(data)
 assert len(widths)==len(names) and all(len(r)==len(names) for r in rows), (name,len(names),len(widths),rows[:1])
 return dict(name=name,columns=names,widths=widths,rows=rows)
def ids(x):return [M[z] for z in x.split()]
def group(cats):return [x for x in F if x['category'] in cats.split('|')]
def union(*groups):return list({r['id']:r for group in groups for r in group}.values())
def details(name,rows):
 return makeTab(name,'ID|Агентство|Приём|Наблюдение|Проблема|Ограничение|Что проверить в STRUCTURA|Оценка|Источник|Снимок',[16,23,36,55,40,44,55,14,18,17],rows,'id agency title description pain weak example score url shot')
good=[r for r in F if r['category']!='Недостаток']
pain=union(group('Боли|Финансовые потери|Скрытый спрос|Время|До и после|Квиз'),ids('WORLD43 WORLD30 WORLD51 CIS43 CIS42 CIS40 WORLD18 VIS19 VIS5 WORLD34 CIS22 VISB9'))
trust=d['trust_mechanics'];noCases=[r for r in trust if r['noCases'] and r['now'] and r['category']!='Недостаток']
catalog=d['catalog_patterns'];inter=d['interactive_elements'];prices=d['pricing_mechanics']
calc=union(group('Калькулятор'),ids('VIS5 VIS15 VISB2 VISB3 CIS27 WORLD18 WORLD37 WORLD38 WORLD22'))
quiz=union(group('Квиз'),ids('WORLD6 CIS21 WORLD36'))
hidden=union(group('Скрытый спрос|Квиз|Боли'),ids('WORLD18 VIS19 VIS5 CIS25 VISB9 WORLD53 WORLD43 WORLD19 WORLD50 WORLD30'))
unusual=[r for r in good if r['rare']]
def byflag(flag):
 u=set();rows=[]
 for x in d['signals']:
  if x['feature']!=flag or x['sid'] in u:continue
  rows.append(x);u.add(x['sid'])
 return rows
def evidence(name,key):
 return makeTab(name,'ID сайта|Агентство|Короткий фрагмент|Страница|Признак|Способ отбора|Снимок страницы',[18,28,54,23,28,30,20],byflag(key),'sid agency fragment url feature method screen')
def first(name,rows):
 return makeTab(name,'ID сайта|Агентство|Заголовок или его начало|Текст рядом|Маркер проблемы|Цифры|Цена, сигнал|Сроки|Гарантия|Призыв 1|Призыв 2|Медиа, пиксели|Видео|Демо|Доверие|Текст на ширине 390 px|Страница|Десктоп|Мобильный|Положение первого CTA, px|Источник данных',[17,25,48,54,38,25,33,32,18,28,28,30,16,30,25,48,16,18,18,22,22],rows,'sid agency heading subhead pain numbers price timing guarantee cta1 cta2 media video demo trust mobile url desktopShot mobileShot firstCTA mode')
def struct(name,arr):
 return makeTab(name,'ID страницы|Агентство|Тип|Заголовок|Порядок заголовков, до 12|Призывы|Сигналы|Страница|Снимок',[26,22,20,45,95,43,50,16,16],arr,'pid agency kind h1 headingOrder CTA signals url firstShot')
base=makeTab('Все маркетинговые находки','ID|Агентство|Страница|Какая боль клиента затрагивается|Что именно делает агентство на сайте|Как работает этот маркетинговый приём|Почему он заслуживает внимания|Как мы можем применить его в STRUCTURA|Конкретный пример адаптации для нашего сайта|Скриншот|Категория|Оценка применимости|Сложность реализации|Мои комментарии|Мой статус отбора',[15,23,16,38,54,47,45,52,54,17,24,17,19,37,29],F,'id agency url pain description principle strong adapt example shot category score difficulty comment selection')
pains=makeTab('Боли и их подача','Агентство|Отрасль или сфера|Целевая аудитория|Конкретная боль|Короткая формулировка|Как раскрывается проблема|Как показаны последствия|Как предлагается решение|Следующий шаг|Как адаптировать|Страница|Скриншот',[26,24,28,43,34,52,45,45,30,52,16,17],pain,'agency industry audience pain quote description principle strong action adapt url shot')
strategic=makeTab('Рекомендации для STRUCTURA','ID|Вопрос|Рекомендация|Реализация и аргумент|Связанные карточки|Источник',[14,30,42,90,35,18],rec,'id question idea body refs url')
method=[
['Охват','12.12.2026. Две исходные волны, 440 записей и 442 разных домена. Запись соответствует исходному бренду или объединённой группе. Юридическое тождество всех компаний не проверялось.'],
['Частичный статус','По доступным страницам собраны исходные признаки. Полное изучение всех коммерческих ветвей и всех состояний интерфейса не подтверждено. В выборке ручного разбора есть отдельные наиболее ценные примеры.'],
['Снимки','Откройте изображения по ссылкам в книге. Для переноса сохраните папку 13_Screenshots рядом с книгой. Снимок передаёт состояние раздела, часть подробностей может находиться ниже или в закрытом ответе.'],
['Доли','В знаменателе есть положительный сигнал либо доступна главная и ещё минимум две страницы. Пропущенные маркеры не доказывают отсутствия приёма. Разметка чувствительна к языку, шаблонному меню и публикациям.'],
['Сигналы','Лексический поиск по тексту и маршрутам используется для предварительного отбора. Прайс конкурента может оказаться примером расчёта или ценой внешнего сервиса. Подтверждённые описания ищите на листе подачи стоимости.'],
['Первые экраны','Ширина 1440 и 390 пикселей. Записаны краткие начала заголовков, ближайшая подпись и видимые ссылки по положению в разметке. Пустое поле означает отсутствие извлечённого признака. Мобильный режим — смена ширины.'],
['Оценка','Среднее 14 экспертных критериев от 1 до 10. У недостатков оценена приоритетность исправления по четырём критериям. Показывает пригодность для тестирования. Конверсия неизвестна.'],
['Отбор','Столбцы N и O на первом листе можно заполнять в Excel. В браузере личные пометки хранятся отдельно, их можно переносить через JSON.'],
['Границы наблюдений','Подробности проверки, словарь правил, виды недостаточных данных и файл продолжения находятся в папках 15_Methodology и 16_Progress.']]
ranked=[('01 Находки',good,100),('02 Работа с болями',pain,100),('03 Первые экраны',group('Первый экран'),50),('04 Скрытый спрос',hidden,50),('05 Ценность',union(group('До и после|Демонстрация|Финансовые потери|Время'),prices),50),('06 Доверие',trust,50),('07 Доверие без кейсов',noCases,50),('08 Возражения',group('Возражения|Снижение риска'),50),('09 Призывы',union(group('CTA|Форма|Лид-магнит'),ids('VIS6 VIS17 CIS4 WORLD29 WORLD18 CIS24 MORE63 WORLD33 PLUS17 VIS19')),50),('10 Цена',prices,30),('11 Интерактив',inter,30),('12 Диагностика и расчёт',union(calc,quiz,group('Скрытый спрос')),30),('13 Структура страниц',ids('CIS3 CIS37 CIS49 WORLD26 WORLD15 WORLD34 VIS5 VIS7 VIS8 CIS24 CIS2 WORLD43 WORLD33 VIS4 WORLD18 WORLD46 CIS30 VISB11 SOL1 TASK1 TASK2 TASK3 TASK4 TASK5 TASK6 MORE278 MORE168 MORE81 MORE236 MORE71'),30),('14 Каталоги',catalog,30),('15 Редкие',unusual,30),('16 Сайты',ids('CIS3 WORLD26 WORLD34 CIS31 WORLD18 CIS24 WORLD46 VIS8 WORLD43 CIS26 VIS19 CIS10 MORE168 WORLD4 CIS49 VIS15 CIS1 CIS8 CIS13 CIS43 VISB8 VISB10 WORLD55 WORLD40 VISB9 VIS7 VIS1 CIS41 CIS30 VISB6'),30),('17 Для запуска',[x for x in good if x['now']],30),('18 Недостатки',group('Недостаток'),30)]
books={};main=[base,pains,first('Первые экраны',d['first_screens']),makeTab('Заголовки','ID сайта|Агентство|Заголовок|Следующий текст|Основной CTA|Страница|Снимок',[18,25,60,54,31,16,18],d['first_screens'],'sid agency heading subhead cta1 url desktopShot'),details('Офферы',union(group('Первый экран|Лид-магнит|Цена|CTA'),ids('CIS1 CIS15 WORLD5 WORLD16 VIS6 VIS15'))),details('Финансовые потери',union(group('Финансовые потери'),calc)),evidence('Потери рабочего времени','Потери времени'),details('Скрытые потребности',hidden),makeTab('Эмоциональные мотивы','ID|Агентство|Мотив, гипотеза|Потребность|Ситуация|Свидетельство|Ограничение|Источник',[16,23,30,34,46,54,43,18],F,'id agency motive need pain description weak url'),details('До и после',group('До и после')),details('Демонстрации решений',group('Демонстрация')),details('Калькуляторы',calc),details('Квизы',quiz),details('Лид-магниты',union(group('Лид-магнит'),ids('CIS1 CIS15 CIS24 CIS7 VIS6 WORLD12'))),details('Интерактивные элементы',inter),details('Формирование доверия',trust),details('Доверие без кейсов',noCases),details('Обработка возражений',group('Возражения|Снижение риска')),details('Подача стоимости',prices),details('Гарантии и снижение рисков',union(group('Снижение риска'),ids('CIS12 CIS16 CIS26 VIS22'))),makeTab('Призывы к действию','ID|Агентство|Точный текст|Контекст|Намерение, оценка|Координата Y|Холодный трафик|Страница',[28,24,42,23,25,16,32,18],d['calls_to_action'],'id agency label location intent y cold url'),makeTab('Формы заявок','ID|Агентство|Страница|Полей в разметке|Типы и подсказки|Что проверить|Источник|Кадр страницы',[28,24,20,19,62,32,16,18],d['forms'],'id agency location count fields risk url source'),details('Каталоги услуг',catalog),struct('Структуры лендингов',d['structures']),details('Визуальные решения',[x for x in F if x['shot']]),details('Нестандартные находки',unusual),details('Ошибки конкурентов',group('Недостаток')),strategic,makeTab('Сводная статистика','Предварительный признак|Агентств с сигналом|Агентств проверено|Доля агентств|Неизвестно, агентств|Сайтов с сигналом|Сайтов проверено|Доля сайтов|Неизвестно, сайтов|Метод',[35,19,18,17,19,19,18,17,19,50],d['statistics'],'feature agencies checked rate unknown sites checkedSites siteRate unknownSites method'),makeTab('Реестр агентств','ID|Агентство|Страна|Сайты|Страниц|Снимков|Карточек|Статус|Исходный файл|Строка',[17,29,25,55,14,15,14,18,43,13],d['agencies'],'aid agency country urls pages screens findings state source line'),makeTab('Реестр страниц','ID страницы|Агентство|Прямая ссылка|Тип по маршруту|Режим|Первый заголовок|Снимков|Карточки|Снимок страницы',[27,26,18,23,26,55,15,26,18],d['researched_pages'],'pid agency url kind mode h1 nShots findings firstShot'),makeTab('Непроверенные сайты','ID сайта|Агентство|Адрес|Состояние|Причина',[18,30,18,24,70],[s for s in d['sites'] if not s['visual']],'sid agency url access failure'),makeTab('Методология исследования','Параметр|Как читать данные',[32,108],method)]
assert len(main)==33
books['01_Маркетинговые_находки_400_агентств']=main
books['03_Боли_и_способы_воздействия']=[pains,details('Помочь обнаружить проблему',hidden),details('Экономика',prices),evidence('Исходные фразы','Боли'),evidence('Время','Потери времени'),evidence('Потери','Финансовые потери'),makeTab('Проверка ползунков','Агентство|Было|Стало|Исходные значения|После изменения|Страница|Снимок после',[28,16,16,58,58,18,18],[[z['agency'],z['old'],z['new'],z['was'],z['became'],z['url'],'13_Screenshots/'+z['file']] for z in probes])]
tops=[];seen=set()
for k,rows,n in ranked:
 rows=union(rows)
 if k.startswith('16'):
  used=set();rows=[r for r in rows if r['aid'] not in used and not used.add(r['aid'])]
 else:rows=sorted(rows,key=lambda x:(-x['score'],not x['shot'],x['id']))
 top=details(k,rows[:n])
 if k.startswith('13'):top=struct(k,[next(x for x in d['researched_pages'] if x['pid']==pid) for pid in dict.fromkeys(r['pid'] for r in rows[:n])])
 tops.append(top)
 for rank,r in enumerate(rows[:n],1):seen.add((k,rank,r['id'],r['url']))
books['04_Лучшие_маркетинговые_механики']=tops+[makeTab('Оценки по критериям',list(d['scores'][0]),[16]+[19]*14,d['scores'],'') if False else makeTab('Оценки по критериям',list(d['scores'][0]),[16]+[19]*14,[list(r.values()) for r in d['scores']]),makeTab('Повторяемость','ID|Семейство приёмов|Агентств в ручной подборке|Связанные карточки',[16,42,25,75],d['marketing_mechanics'],'mid mechanic agencies findings')]
books['05_Доверие_без_кейсов']=[details('Применимо сейчас',noCases),details('Снижение риска',group('Снижение риска|Возражения')),details('Проверяемый результат',ids('CIS26 CIS34 VIS21 VISB10 CIS1 CIS24 WORLD43 CIS37 WORLD46 WORLD49 VISB6')),makeTab('Нет маркера кейсов','ID|Агентство|Главная|Проверено страниц|Статус свидетельства',[17,30,18,20,55],[s for s in d['sites'] if s['cases'].startswith('На изученных')],'sid agency url pages cases'),evidence('Основатель','Основатель')]
books['06_Анализ_каталогов_услуг']=[details('Каталоги и навигация',catalog),details('Как сузить выбор',union(hidden,ids('WORLD26 WORLD29 CIS4'))),evidence('Сигналы каталогов','Каталог сценариев'),evidence('По отраслям','Отраслевые страницы'),makeTab('Масштабирование','Сценариев|Навигация|Контроль качества|Пример',[17,56,60,18],[[500,'Семейство по операции, синонимы и ссылки из отраслей.','Проверять путь до карточки и пустые результаты.',M['WORLD28']['url']],[1000,'Динамические фильтры с числом результатов, общий поиск по системам и роли.','При пустой выдаче убирать один фильтр и предлагать запрос.',M['CIS3']['url']],[2000,'Один сценарий с разными входами, отдельная версия и владелец условий.','Устаревшие цены скрывать до проверки. Объединять похожие страницы, сохраняя различия процессов.',M['WORLD26']['url']]])]
books['07_Оригинальные_идеи_STRUCTURA']=[makeTab('Все идеи','ID|Направление|Идея или формулировка|Как реализовать|Что проверить|Комментарий|Статус',[14,29,51,70,53,35,25],d['original_ideas'],'id group idea how test comments status'),strategic]
Path('work/books').mkdir(exist_ok=True)
for name,tabs in books.items():
 Path('work/books/'+name+'.json').write_text(json.dumps(tabs,ensure_ascii=False),'utf8')
 print(name,len(tabs),sum(len(t['rows']) for t in tabs))
Path('work/recs.json').write_text(json.dumps(rec,ensure_ascii=False),'utf8')
with (db/'rankings.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['list','position','finding','url']);w.writerows(sorted(seen))

