from data import *
from textwrap import wrap
import itertools
st=stats()
def asc(arr):return sorted(arr,key=lambda r:(r['level'],-(r['priority'] or 0),r['problem_id']))
def industry(a):return I[a['industry_id']]['industry']
def btype(a):return T[a['type_id']]['business_type']
def select(*keys):return [{k:x[k] for k in keys} for x in []]
def inds(q):return join(industry(a) for a in q)
def cases(q):return join(a['manifestation_id'] for a in q)
def pids(q):return set(a['problem_id'] for a in q)
def reportlinks(r):return ' '.join('['+s+']('+src[s]['url']+')' for s in refs(r))
def totals(q):return [len(set(a['industry_id'] for a in q)),len(set(a['type_id'] for a in q)),len(q),len(pids(q)),len(set(s for a in q for s in refs(a))),len(pids([a for a in q if confirmed(a)])),len(pids([a for a in q if any(e['category'] in actual for e in E[a['manifestation_id']])]))]
rankdir=Path('05_Rankings')
def reviewed(r):return r['priority'] is not None and r['mechanism'] in hand
ranking=[a for a in asc(P.values()) if reviewed(a)]
def rank(name,test,sort=None,limit=100,local=None):
 rows=[]
 for r in ranking:
  p=r['problem_id'];q=groups[p]
  if not test(r):continue
  if local:q=[a for a in q if local(a)]
  if not q:continue
  rows.append(dict(problem_id=p,problem=r['problem'],grade=r['level'],score=r['priority'],known_weight=r['weight_used'],cases=cases(q),source_ids=join(s for a in q for s in refs(a)),basis=r['basis'],measure=sort(r) if sort else r['priority']))
 if sort:rows.sort(key=lambda x:-x['measure'])
 hdr='problem_id problem grade score known_weight cases source_ids basis measure'.split()
 csvout(rankdir/(name+'.csv'),rows[:limit],hdr)
 return len(rows[:limit])
def rankings():
 d={}
 for name,pred in [('01_Экономическая_значимость',lambda r:r['level']!='C' or bool(scoremap[r['problem_id']]['q03'])),('02_Распространённость',lambda r:bool(scoremap[r['problem_id']]['q01'])),('03_Спрос_A',lambda r:r['paid']),('04_Скрытые',lambda r:r['hidden'] and r['level']!='C'),('05_Собственники',lambda r:r['owner'] and r['level']!='C'),('06_Время',lambda r:r['example'] in time),('07_Стоимость_ошибки',lambda r:r['example'] in ['K025','K001']),('08_Межотраслевые',lambda r:r['industry_count']>1 and r['level']!='C'),('10_Скрытый_спрос_Б',lambda r:r['hidden'] and not r['paid'] and r['level']!='C' and scoremap[r['problem_id']]['q05']>=6)]:
  z=name[:2];fn={'06':lambda r:time[r['example']][0],'07':lambda r:E[r['example']][0]['rub_low'],'08':lambda r:r['industry_count'],'03':lambda r:scoremap[r['problem_id']]['q09']}.get(z)
  local={'03':confirmed,'04':lambda a:a['hidden'],'05':lambda a:a['owner'],'10':lambda a:a['hidden'],'06':lambda a:a['manifestation_id'] in time,'07':lambda a:a['manifestation_id'] in ['K025','K001']}.get(z)
  d[name]=rank(name,pred,fn,local=local)
 typ=[]
 for m in ['R054','R058','R028','B016','K801']:
  a=ms[m];e=E[m][0]
  typ.append(dict(business_type=btype(a),country=a['country'],case_id=m,observed_rub=e['rub_low'],period=e['period'],expense=e['basis'],problem=a['title'],source=a['sources']))
 csvout(rankdir/'09_Типы_с_расходами.csv',sorted(typ,key=lambda x:-x['observed_rub']))
 d['09_Типы_с_расходами']=len(typ)
 for i in I:d[i]=rank(i,lambda r:r['level']!='C',limit=30,local=lambda x:x['industry_id']==i)
 save(rankdir/'README.md','# Рейтинги для проверки\n\nПредельный размер 100, по типам 50, по каждой отрасли 30. Пустые списки содержат только названия колонок. Для № 02 нет обследования сопоставимых целевых компаний. В № 09 показаны только типы с денежной оценкой реально названных затрат на устранение. Это замена отсутствующему измерению покупательского бюджета. Смешаны разные периоды расходов, порядок по наблюдаемой сумме не оценивает свободный остаток.\n\nСначала уровень A, затем B. В № 01 включены также C с выделенной оценкой ущерба, в № 03, 06 и 07 возможен проверенный единичный случай. Внутри уровня порядок по индексу. Для № 03 сортировка по свидетельству платежа, № 06 по нижней границе часов на операцию или ожидание, № 07 по нижней оценке ошибки в RUB, № 08 по числу отраслей. Это столбец measure. Не путать группы A и Б по спросу с уровнями свидетельств A–D. В № 10 «скрытый» относится к выводу аналитика. Отраслевые файлы показывают общий приоритет механизма при наличии местного примера. Сюжет указывается для механизма целиком, случаи ограничены отраслью.\n\n'+ '\n'.join('- '+name+' '+I.get(name,{}).get('industry','')+' — '+str(cnt) for name,cnt in d.items()))
 print('ratings',list(d.items())[:10])
def industrydocs():
 for i,it in I.items():
  q=[a for a in ms.values() if a['industry_id']==i];ty=[a for a in T.values() if a['industry_id']==i];f=F[ty[0]['type_id']]
  z=['# '+it['industry'],'Исследование МСП, 12 декабря 2026 года. Есть сведения по '+str(len(set(a['type_id'] for a in q)))+' из '+str(len(ty))+' типов. Всего '+str(len(q))+' наблюдений. Оценки A–C относятся к механизму по всей базе. Локальная опора указана рядом.','## Как устроена работа. Гипотеза для проверки',f"Доход — {f['revenue'].lower()}. Расходы — {f['costs']}. Предмет контроля — {f['kpi']}. Признак масштаба — {f['target']}.",f"Ход работы — {f['operations']}. Роли — {f['roles']}. Документы — {f['documents']}. Проверить, на чём основано решение «{f['decision']}» и доступны ли данные ({f['information']}).",'## Экономика и роль собственника']
  for key,flag in [('Личное участие','O'),('Возможная скрытая потеря','H'),('Расходы на устранение','P')]:
   ls=[a for a in q if (confirmed(a) if flag=='P' else mark(a,flag))]
   z.append('**'+key+'** — '+(' / '.join(a['manifestation_id']+' '+a['title'] for a in ls) or nd)+'.')
  costs=[e for a in q for e in E[a['manifestation_id']]]
  z.append('Денежные ориентиры приведены раздельно. Наибольшую чистую потерю без сравнимых периодов определить нельзя.' if costs else 'Сравнимых оценок потерь для ранжирования нет.')
  for e in sorted(costs,key=lambda e:-e['rub_low']):z.append('- '+e['manifestation_id']+' '+e['category']+' — '+moneystr(e)+'.')
  for j in dict.fromkeys(r['subindustry_id'] for r in ty):
   z+=['## '+J[j]['subindustry'],'В плане — '+join(t['business_type'] for t in ty if t['subindustry_id']==j)+'.']
   for c in countries:
    local=[a for a in q if T[a['type_id']]['subindustry_id']==j and a['country']==c]
    z+=['### '+countries[c]]
    if not local:z+=['Нет подтверждённых данных для этой подотрасли в стране.']
    for a in local:
     m=a['manifestation_id'];pr=P[a['problem_id']]
     z+=[f"**{m}. {a['title']}**  \n{btype(a)}, {a['region']}. {a['company']}. Участник — {a['actor']}.",a['situation']+' '+a['impact']+' '+('' if a['response']==nd else a['response']),f"Механизм {pr['level']}, местная опора {state(a)}. {reportlinks(a)}  \nПроверить — {a['missing']}."]
  z+=['## Пробелы по типам бизнеса']
  for c in countries:z+=['**'+countries[c]+'** — '+(', '.join(a['business_type'] for a in cov if a['country']==c and a['industry_id']==i and not a['n_cases']) or 'по каждому типу есть хотя бы одно наблюдение')+'.']
  z+=['## Источники']+['- ['+s+' — '+src[s]['title']+']('+src[s]['url']+'). '+src[s]['publisher']+', '+src[s]['published']+'. '+src[s]['summary'] for s in sorted(set(s for a in q for s in refs(a)))]
  save(Path('04_Industry_Reports')/(i+'_'+it['industry']+'.md'),'\n\n'.join(z))
def view(rows,k,h):
 keys=k.split();head=h.split('|');assert len(keys)==len(head)
 return [dict(zip(head,[r[j] for j in keys])) for r in rows]
def book():
 pages=[]
 def sheet(n,title,r):
  assert r,n
  name=f'{len(pages)+1:02} '+n;assert len(name)<=31,name
  pages.append(dict(name=name,title=title,rows=[list(r[0])]+[list(o.values()) for o in r]))
 sheet('Инструкция','Карта проблем малого и среднего бизнеса', [dict(Раздел=n,**{'Что показывает':b,'Как читать':k}) for n,b,k in [
 ('Срез 12.12.2026','Россия, Казахстан и Беларусь. Срез неполный.','Начните с листа 08. Включите фильтры страны, типа бизнеса и отдела.'),
 ('Единица анализа','Один механизм может встретиться в нескольких отраслях.','ID проблемы связывает случаи. ID проявления указывает на конкретный эпизод.'),
 ('Факты и допущения','A — сильная опора, B — несколько источников, C — отдельный сигнал.','Гипотезы D вынесены на лист 21. Ноль во флаге означает отсутствие отметки.'),
 ('Охват','Пара типа бизнеса и страны с наблюдением.','На листе 25 есть все запланированные пары, включая пустые.'),
 ('Экономика','Рубли по курсам Банка России на 02.12.2026, X07.','Разделяйте долг, потери, риск и расход. Не суммируйте строки разных категорий.'),
 ('Приоритет','Пустое поле означает, что для оценки не хватает данных.','Сопоставляйте балл и вес оценённых критериев. Веса и причины приведены на листе 23.'),
 ('Спрос','Оплата действий по конкретному случаю.','Ни по одному случаю нет согласия на дополнительный расход 120–200 тыс. ₽.'),
 ('Источники','Даты с неполной точностью воспроизведены как текст.','На листе 20 нажмите ссылку. На листе 08 один случай может иметь несколько ID источников.'),
 ('Полные карточки','Поля раздела 14 задания сохранены в cards_65.csv.','Это срез базы. Изменения в копии книги не переходят в отчёты или SQLite.')]])
 summary=[]
 for c in [*countries,None]:
  q=[r for r in ms.values() if not c or r['country']==c]
  summary.append(dict(zip('Страна|Отрасли|Типы|Случаи|Проблемы|Материалы по случаям|С расходом|С потерями|Сегменты с данными|План|Охват'.split('|'),[countries.get(c,'Все страны'),*totals(q),len(set((a['country'],a['type_id']) for a in q)),len(T)*(1 if c else 3),0])))
 sheet('Сводная статистика','Охват сегментов и источники наблюдений',summary)
 sheet('Отрасли','Признаки целевой компании по отраслям',view(I.values(),'industry_id industry target margin costs kpi','ID|Отрасль|Масштаб|Доход|Затраты|Показатели'))
 sheet('Подотрасли','Подотрасли в плане исследования',view(J.values(),'subindustry_id subindustry industry_id','ID|Подотрасль|ID отрасли'))
 sheet('Типы бизнеса','Укрупнённые коды видов деятельности',view(T.values(),'type_id business_type industry_id subindustry_id ru_okved kz_oked by_oked reference','ID|Тип бизнеса|Отрасль|Подотрасль|ОКВЭД 2|ОКЭД РК|ОКРБ|Опора'))
 sheet('Профили компаний','Гипотезы о работе компании для проверки',view(F.values(),'type_id business_type status target revenue costs kpi roles acquisition operations documents key_person decision information season_region local_evidence','ID|Тип|Статус|Масштаб|Выручка|Затраты|Показатели|Участники|Канал|Процесс|Документы|Ключевая роль|Решение|Данные|Сезон и регион|Наблюдения'))
 def plist(ls):return view(ls,'problem_id problem level countries industry_count case_count independent_groups owner hidden paid financial example priority weight_used basis','ID|Механизм|Уровень|Страны|Отраслей|Случаев|Групп источников|Владелец|Скрытый аспект|Расход|Оценка потерь|Пример|Индекс|Вес из 100|Предел вывода')
 sheet('Уникальные проблемы','Механизмы и уровень подтверждения',plist(asc(P.values())))
 sheet('Отраслевые проявления','Рабочая ситуация, последствия и свидетельства',brief)
 for c,n in zip(countries,['России','Казахстана','Беларуси']):sheet('Проблемы '+n,'Наблюдения в компаниях '+n,[a for a in brief if a['Страна']==countries[c]])
 sheet('Финансовые потери','Потери, риски, долг и текущие затраты',view(econ+[dict(manifestation_id=x['manifestation_id'],category='Сценарий. '+x['scenario'],period='эпизод',currency=x['currency'],low=x['amount'],high=x['amount'],rub_per_unit=rate[x['currency']],rub_low=round(x['amount']*rate[x['currency']],2),rub_high=round(x['amount']*rate[x['currency']],2),basis=x['assumption'],country=ms[x['manifestation_id']]['country'],sources=x['source_ids'],problem_id=ms[x['manifestation_id']]['problem_id']) for x in scenario],'manifestation_id category period currency low high rub_per_unit rub_low rub_high basis country sources problem_id','Случай|Категория|Единица|Валюта|От|До|Курс|От в ₽|До в ₽|Основание|Страна|Источники|Проблема'))
 for idx,(n,ttl) in enumerate([('Потери рабочего времени','Затраты времени и календарные задержки'),('Проблемы собственников','Личное участие собственников'),('Скрытые проблемы','Предполагаемые скрытые последствия'),('Подтверждённый спрос','Действия, на которые потратили деньги'),('Признаки платёжеспособности','Масштаб и расходы без вывода о свободных деньгах')]):
  sheet(n,ttl,[b for b,a in zip(brief,ms.values()) if [a['time_signal'],a['owner'],a['hidden'],confirmed(a),a['size_band']!=nd or mark(a,'P')][idx]])
 sheet('Межотраслевые проблемы','Механизмы в нескольких отраслях',plist([a for a in asc(P.values()) if a['industry_count']>=2]))
 sheet('Рейтинг проблем','Индекс приоритета проверки по 13 критериям',[{**dict(zip(['ID','Проблема','Уровень'],[a['problem_id'],a['problem'],a['level']])),**{dict(priority='Индекс',weight_used='Вес из 100').get(k,k):v for k,v in scoremap[a['problem_id']].items() if k!='problem_id'}} for a in ranking])
 sheet('Источники','Публикации и связь с механизмами',view(src.values(),'source_id title url country publisher published accessed kind cluster confidence summary limitations industries problem_ids http','ID|Публикация|Ссылка|Страна|Издатель|Дата|Обращение|Тип|Группа|Надёжность|Содержание|Ограничение|Отрасли|Проблемы|HTTP'))
 sheet('Непроверенные гипотезы','Что может опровергнуть гипотезу',view(hyp,'hypothesis_id manifestation_id level hypothesis test','ID|Случай|Уровень|Гипотеза|Как проверить'))
 def cv(arr):return view(arr,'segment_id country business_type industry_id state n_groups n_cases n_problems sized with_cost next_step','Сегмент|Страна|Тип бизнеса|Отрасль|Статус|Групп|Случаев|Проблем|Есть штат|Есть потери|Следующий шаг')
 sheet('Пробелы исследования','Сегменты без локального свидетельства',cv([a for a in cov if not a['n_cases']]))
 sheet('Методика оценки','Обоснование известных оценок по критериям',view(reasons,'problem_id criterion criterion_name points weight justification','Проблема|Номер|Критерий|Балл|Вес|Обоснование'))
 sheet('Справочник полей','Содержание полной карточки',[dict(Номер=j,Поле=title,Раздел=next(t for n,t in [(10,'Идентификация'),(26,'Описание'),(36,'Последствия'),(46,'Поведение'),(55,'Экономика'),(65,'Доказательства')] if j<=n),**{'С данными или пометкой гипотезы':sum(b[title]!=nd for b in cards)}) for j,title in enumerate(titles,1)])
 sheet('Статус исследования','План и фактический охват по сегментам',cv(cov))
 save(w/'sheets.json',json.dumps(pages,ensure_ascii=False))
if __name__=='__main__':rankings();industrydocs();book()

