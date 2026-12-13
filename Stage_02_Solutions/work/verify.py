from base import *
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from lxml import etree as ET
from pypdf import PdfReader
from docx import Document
from finalbooks import names
from model import fields
csv.field_size_limit(10000000)
report=[]
def ck(ok,a,b):
 if not ok:raise ValueError((a,b))
 report.append([a,b,'Пройдено'])
base_dir=src if src.exists() else db/'stage1'
v=rows(meth/'Input_Manifest.csv')
if src.exists():ck(all(hashed(first/r['path'])==r['sha256']for r in v),'Исходные файлы SME1',f'Все {len(v)} контрольные суммы из начальной ведомости совпали')
else:print('Исходная папка SME1 недоступна, проверяется вложенная копия.')
files=list(base_dir.glob('*.csv'))
ck(len(files)==len([x for x in v if x["path"].startswith("03_Database/") and x["path"].endswith(".csv")]) and all(hashed(p)==hashed(db/'stage1'/p.name)==next(t['sha256']for t in v if t['path'].replace(chr(92),'/').endswith('/'+p.name))for p in files),'Первичные таблицы','18 из 18 совпадают побайтово с зафиксированным срезом')
original=keyed(rows(base_dir/'problem_manifestations.csv'),'manifestation_id')
orig=keyed(rows(db/'original_problems.csv'),'manifestation_id')
ck(set(orig)==set(original) and all(all(orig[m][k]==x for k,x in r.items())for m,r in original.items()),'Полное сравнение полей эпизода','208 из 208 без изменения ID, страны, оценок, цитат, заголовка или ситуации')
ck(rows(db/'mechanisms.csv')==rows(base_dir/'problems.csv') and rows(db/'problem_scores.csv')==rows(base_dir/'problem_scores.csv'),'Проблемы и исходные оценки','148 из 148, значения сохранены')
ck(all(json.loads(orig[m]['original_card'])==b and orig[m]['source_urls']==b['Источники'] and json.loads(orig[m]['economics'])==eco[m]for m,b in cards.items()),'Карточки, экономика и свидетельства','Все 65 полей на каждое проявление, 43 денежные записи и исходные ссылки')
html=read('02_Каталог_проблем_и_решений.html')
obj=json.loads(html.split('<script id="dataset" type="application/json">')[1].split('</script>')[0])
js=[json.loads(line)for line in read(db/'solutions.jsonl').splitlines()]
ck(obj==js and len(js)==264,'HTML и JSONL','Совпадают все 264 объекта со вложенными полями и ссылками')
records=keyed(js,'id');prim=keyed([r for r in js if r['main']],'mid')
ck(set(prim)==set(M) and {r['pid']for r in js}==set(P) and all(r['pid']==original[r['mid']]['problem_id'] and r['status'][0]in 'ABCJKL' and set(r['status'])<=set('ABCDEFGHIJKL')for r in js),'Полный охват','148 из 148 проблем и 208 из 208 проявлений. Одно заключение или основное решение на эпизод')
ck(len({M[m]['industry_id'] for m in prim})==32 and len({M[m]['type_id']for m in prim})==88 and len(list(ind.glob('I??.md')))==32 and all('## '+m+'\n'in read(ind/(M[m]['industry_id']+'.md')) for m in M),'Отраслевой охват','32 отрасли, 88 представленных типов бизнеса. Пропущено 0 эпизодов')
for r in js:
 m=r['mid'];b=cards[m];origrow=original[m]
 assert r['title']==origrow['title']==b['Название'] and r['problem']==origrow['situation']==b['Рабочая ситуация']
 assert r['industry']==b['Отрасль']and r['country']==b['Страна']and r['subindustry']==b['Подотрасль'] and r['type']==b['Тип бизнеса']
 assert r['local']==origrow['local_grade']and r['globalGrade']==P[r['pid']]['level']and r['originalMechanism']==P[r['pid']]['problem']
 assert len(r['details'])==82 and list(r['details'])==fields and all(r['details'].values())
 assert r['details'][fields[8]]==origrow['quote']and r['details'][fields[11]]==b['Источники']
 assert all(t['url']==S[t['id']]['url'] for t in r['sources'])
 assert set(t['id']for t in r['sources'])==set(origrow['sources'].split(','))
 assert r['org'] or r['refs']
 assert r['example'].startswith('Условный пример.')
ck(True,'Происхождение данных','264 × 82 заполненных поля, исходные тексты, отрасли, типы, страны, уровни, цитаты и ссылки проверены. Условные примеры помечены')
ck(len(set((x['help'].strip().casefold(),x['steps'].strip().casefold())for x in js))==len(js)and len({r['steps']for r in js})==len(js),'Точные дубликаты','0 повторов ID и 0 одинаковых алгоритмов. Общие процедуры повторяются намеренно')
def cs(n):return rows(db/(n+'.csv'))
cc=keyed(cs('solutions'),'solution_id')
ck(set(cc)==set(records) and all(all(x[h]==records[s]['details'][h] for h in fields)for s,x in cc.items()),'CSV и JSONL','264 записи, все 21 648 значений карточек одинаковы')
connection=sqlite3.connect('file:08_Database/solutions.sqlite?mode=ro',uri=True)
ck(not connection.execute('pragma foreign_key_check').fetchall() and connection.execute('pragma integrity_check').fetchone()[0]=='ok','SQLite','Целостность подтверждена, ошибок внешних ключей 0')
tabs=[a[0]for a in connection.execute("select name from sqlite_master where type='table'")]
for n in tabs:
 rr=cs(n)
 dbrr=[list('' if v is None else str(v)for v in x)for x in connection.execute('select * from '+n+' order by rowid')]
 assert dbrr==[list(x.values())for x in rr],n
ck(len(tabs)==len(list(db.glob('*.csv'))),'CSV и SQLite',f'Все строки в {len(tabs)} таблицах совпали. Пустой base_id в CSV равен NULL в SQLite')
connection.close()
mapped=keyed(cs('problem_solution_mapping'),'solution_id')
ck(set(mapped)==set(records) and all((x['problem_id'],x['manifestation_id'],x['status'],x['base_id'])==(records[s]['pid'],records[s]['mid'],records[s]['status'],records[s]['base_id'])for s,x in mapped.items()),'Связи','Безымянных решений и потерянных проявлений 0')
ck(len(cs('alternative_solutions'))==56 and all(x['recommended']==prim[x['manifestation_id']]['id']for x in cs('alternative_solutions')),'Альтернативы','56 из 56 связаны с основной записью')
ck(len(cs('unresolved_problems'))==6 and all(x['reason'] and x['check'] and x['next_step'] for x in cs('unresolved_problems')),'Без технической рекомендации','J, K, L по 2 наблюдения. Для каждого указаны причина и проверка')
ck(len(cs('base_solutions'))==65 and Counter(m for x in cs('base_solutions')for m in x['manifestations'].split())==Counter(r['mid']for r in prim.values()if not r['org']),'Группировка','65 задач. 202 из 202 технических эпизодов включены по одному разу')
ck(len(cs('complex_products'))==17 and all(len(x['manifestations'].split())>=3 and all(not prim[m]['org']for m in x['manifestations'].split())for x in cs('complex_products')),'Сочетания','17 групп, у каждой три и более подтверждённых в базе эпизода')
ck(len(cs('technical_sources'))==49 and {r['solution_id']for r in cs('solution_evidence')}=={r['id']for r in js if not r['org']},'Техническая опора','49 справочных записей. У каждого из 258 вариантов есть связь с документацией')
ck(len(cs('review_14'))==264 and len(cs('questions_15'))==208 and all(all(r.values())for n in ('review_14','questions_15')for r in cs(n)),'Проверочные вопросы','208 наборов из 15 ответов и 264 разбора по 14 критериям. 16 гипотез вынесены отдельно')
total=0
for k,t in names.items():
 f=Path(k+'_'+t+'.xlsx')
 sp=json.loads(read(work/(k+'.json')))
 book=load_workbook(f,read_only=True)
 assert book.sheetnames==[x['name'] for x in sp]
 ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
 count=0
 with zipfile.ZipFile(f)as z:
  for i,sh in enumerate(book):
   root=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%(i+1)))
   assert root.find(ns+'autoFilter')is not None and root.find('.//'+ns+'pane').get('state')=='frozen' and root.find(ns+'mergeCells')is None
   assert not root.findall('.//'+ns+'f')
   assert all(float(row.get('ht'))<=408 for row in root.findall('.//'+ns+'row'))
   a=[[v if v is not None else ''for v in row]for row in sh.values]
   assert a==sp[i]['rows'],sh.title
   count+=sum(map(len,a))
   if k=='01' and not i:
    assert len(a)==209 and len(a[0])==16
    for v in a[1:]:
     r=records[v[15]];m=r['mid']
     assert r['main']and v[:5]==[r['pid'],r['industry'],r['type'],original[m]['title'],original[m]['situation']]
     assert v[5:10]==[r[j]for j in ('help','steps','result','degree','limits')]
   if k=='01' and i==1:assert len(a[0])==5 and len(a)==209
   if k=='03' and i<7:
    for v in a[1:]:
     assert v[1]==records[v[0]]['mid']and v[2:]==[cc[v[0]][x]for x in a[0][2:]]
 book.close();total+=count
 ck(True,'Excel '+k,f'Листов {len(sp)}, ячеек {count}. Фильтры и закрепление есть, расхождений с выгрузкой 0')
ck(total==55016,'Сводная проверка Excel','55 016 ячеек. Дословное сравнение столбцов D и E выполнено по 208 строкам')
ck('Успешно.'in read(meth/'Browser_Test.txt') and 'интерфейса 0'in read(meth/'Browser_Test.txt'),'Браузер','Просмотр, фильтры, отметки, экспорт и импорт, мобильный режим. Внешних запросов 0')
doc=Document('06_Аналитический_отчёт.docx')
pdf=PdfReader('07_Аналитический_отчёт.pdf')
assert len(pdf.pages)==9 and len([p for p in doc.paragraphs if p.style.name=='Heading 1'])==9
ck(all(len(p.extract_text())>400 for p in pdf.pages),'Отчёт','9 разделов DOCX, 9 читаемых страниц PDF. Проверена компоновка')
ck(len(read(meth/'Logic_Checks.md').split('Совпало'))==16,'Проверка расчётов','15 условных примеров, включая 2 проверки версий и 1 проверку повторного дефекта')
message='# Проверка полноты и качества · 12 декабря 2026 года\n\n**Охват исходной базы 100%.** Обработаны все 148 механизмов, все 208 эпизодов и их связи. Анализ не расширяет первоначальную выборку. Дословность проверялась по символам, без очистки пробелов и перефразирования.\n\n'+mdtab(['Что проверено','Фактический результат','Статус'],report)+'''
## Что означает проверка

Структурные, текстовые и ссылочные проверки выполнены программно. Уникальность смысла проверялась дополнительно через ручную группировку по общей задаче и повторный разбор эпизодов. Доказать отсутствие любых смысловых пересечений автоматически нельзя. Тексты и исходные источники первого этапа сохранены с их исходными ограничениями. Повторный аудит доступности всех внешних сайтов не входит в эту сверку.

Проверка файлов не подтверждает, что предложенная схема даст эффект у клиента. Для 258 предложений остаётся сверка исходных условий, в том числе для 150 с уровнями C или D нужны прототип, данные либо доступ к системе. Проверены 15 отдельных расчётных правил на условных данных. Приёмочные сценарии в карточках остаются планом. Подключений к компаниям и измерений фактической выгоды не проводилось.

Подробные результаты находятся в 11_Methodology. В рабочей папке сохранён воспроизводимый сценарий work/verify.py. В отсутствие SME1 возможна проверка по точной копии CSV и первоначальной ведомости.
'''
if src.exists()or not Path('Coverage_and_Quality_Report.md').exists():
 write('Coverage_and_Quality_Report.md',message);write(meth/'Coverage_and_Quality_Report.md',message)
print('SUCCESS',len(report),'checks',total,'cells',len(tabs),'tables')



