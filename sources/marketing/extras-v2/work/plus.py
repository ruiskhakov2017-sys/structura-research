from evidence import *
dic={r['id']:r for r in get(Path('work/cand.json'))}
def lines(f):return Path('work/'+f+'.txt').read_text('utf8').strip().splitlines()
notes=lines('newnotes');src=lines('new');assert len(src)==len(notes)==18
info=dict(l.split('|') for l in lines('modules'))
taxonomy=[re.sub(r' PLUS\d+\b','',s)for s in lines('taxonomy')]
adjust={
'K2':'У выдачи есть число результатов. Заявлены 279 работ по 12 отраслям, из них 41 с ИИ. Есть фильтр AI only и переход к устройству процесса.',
'K6':'Рядом с задачей названо место сохранения результата. Пример для бухгалтерии показывает, что произойдёт с банковской выпиской в 1С.',
'K9':'В подборке указано 65 автоматизаций. Рядом с объяснением предлагают скачать JSON. Скачивание и импорт не проверялись.',
'K10':'Короткая переписка об аренде завершается подтверждением встречи. Под диалогом указана цена агента, в примере $399 в месяц.',
'K11':'Список начинается с узнаваемых повседневных задач. Предложено изучить последовательность, проверки и способ оценки по каждому примеру.',
'K12':'На странице шаблонов обещан разбор узлов и перечень нужных аккаунтов. В FAQ есть вопросы о включённых ключах и запросе почты.',
'K19':'Каталог начинается с вопроса о работе, которую больше не хочется выполнять вручную. Пункты названы глаголами для писем, смет, счетов и согласований.',
'K25':'Рядом с задачей указана должность пользователя. Среди примеров сверка счёта по трём документам и подготовка черновика акта о несоответствии для инженера по качеству.',
'K32':'В библиотеке предусмотрен отбор по задаче, команде, установленной системе и отрасли. Одна из задач — остановка рассылки во время активной сделки.',
'K48':'Отраслевой список разделяет доступные направления и те, которые открываются постепенно. Заявлена ссылка с каждого предложения на описание работы агента.'}
rows=[]
for i,l in enumerate(src,1):
 k,m,c,title,quote=l.split('|')
 n=int(m)-1;taxonomy[n]+=' PLUS'+str(i)
 pain,principle,strong,weak,adapt,example=notes[i-1].split('|')
 d=dic[k];pic=d['shot'].split('/')[-1] if k=='K2' else ''
 rows.append(dict(agency=d['agency'],aid=d['aid'],url=d['url'],title=title,quote=quote,category=c,description=adjust.get(k,info[k]),pain=pain,principle=principle,strong=strong,weak=weak,adapt=adapt,example=example,place='',location={'K':'Выбор сценария','Q':'Опрос и пояснения к нему','D':'Сценарий демонстрации'}[k[0]]+' · '+d['h'][:95],filename=pic))
(db/'expert_plus.jsonl').write_text('\n'.join(json.dumps(r,ensure_ascii=False)for r in rows)+'\n','utf8')
Path('work/taxonomy.txt').write_text('\n'.join(taxonomy)+'\n','utf8')
for file,repls in [('combine',[("'ux','design'","'ux','design','plus'")]),('prepare',[("'VISB12'.split()","'VISB12'.split()"),("VIS20 WORLD46 CIS49 VISB12'.split()","VIS20 WORLD46 CIS49 VISB12 PLUS15 PLUS16 PLUS17 PLUS18'.split()"),("WORLD33 WORLD55 CIS37'.split()","WORLD33 WORLD55 CIS37 PLUS18 PLUS17 PLUS15'.split()"),("'VISB12','VIS2'","'VISB12','VIS2','PLUS18'")]),('evidence',[("any(imgmatch(r) for r in [b]+ids)","imgmatch(b)"),("if not result:result.append(","if not result and id.startswith('PLUS'):print('Check',id);result.append('Проверить при повторном обращении')\n  if not result:result.append("),("if shotMatch else 'Иллюстрация к странице'", "if shotMatch else 'Раскрытый ответ FAQ' if (Path('work/faq')/(id+'.json')).exists() else 'Целевая прокрутка к блоку' if f['filename'].startswith('EX-') else 'Иллюстрация к странице'")])]:
 p=Path('work/'+file+'.py');s=p.read_text('utf8')
 if file=='combine' and "'plus'" in s:continue
 if file=='evidence' and "if not result and id.startswith" in s:continue
 for a,b in repls:s=s.replace(a,b)
 p.write_text(s,'utf8')
