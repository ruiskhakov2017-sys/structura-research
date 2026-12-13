from pathlib import Path
import sys, os, json, zipfile, csv, re, hashlib, sqlite3, collections
from urllib.parse import unquote,quote
from openpyxl import load_workbook
from docx import Document
from pypdf import PdfReader
os.chdir(Path(__file__).resolve().parents[1])
db=Path('03_Database')
def readcsv(p):
 with open(p,encoding='utf-8-sig',newline='') as f:
  rows=list(csv.DictReader(f))
  assert all(None not in x and None not in x.values() for x in rows),p
  return rows
def grab(name):return readcsv(db/(name+'.csv'))
def keys(arr,key):
 m={a[key]:a for a in arr};assert len(m)==len(arr)
 return m
def save(p,t):Path(p).write_text(t,encoding='utf-8')
c=sqlite3.connect('file:03_Database/research.sqlite?mode=ro',uri=True)
def num(query):return c.execute(query).fetchone()[0]
assert num('pragma integrity_check')=='ok'
assert not c.execute('pragma foreign_key_check').fetchall()
ts=[v[0] for v in c.execute("select name from sqlite_master where type='table'")]
assert len(ts)==14
for table in ts:assert len(grab(table))==num('select count(*) from '+table),table
assert num('select count(*) from local_cases')==208
assert num("select count(*) from coverage where n_cases>0")==130
assert num('select count(*) from coverage where n_groups>1')==34
assert num('select count(*) from coverage where sized>0')==12
assert num('select count(*) from problems where priority is not null')==54
assert num('select sum(n_cases) from coverage')==208
c.close()
p=keys(grab('problems'),'problem_id')
ms=keys(grab('problem_manifestations'),'manifestation_id')
ss=keys(grab('sources'),'source_id')
assert len(p)==148 and len(ss)==187 and len(set(s['url'] for s in ss.values()))==187
assert len(set(s['cluster'] for s in ss.values()))==181
assert collections.Counter(r['level'] for r in p.values())==dict(A=9,B=23,C=116)
assert [sum(int(r[k]) for r in p.values()) for k in ['paid','financial','owner','hidden']]==[8,8,82,78]
assert len(grab('hypotheses'))==16
assert len(grab('country_comparison'))==174 and len(grab('industry_comparison'))==189
assert len(grab('type_comparison'))==234
ev=grab('evidence')
assert len(ev)==233 and {r['manifestation_id'] for r in ev}==set(ms)
assert len(set(r['source_id'] for r in ev))==161
assert all(ms[r['manifestation_id']]['problem_id']==r['problem_id'] and ss[r['source_id']]['cluster']==r['cluster'] for r in ev)
for m,a in ms.items():
 assert {r['source_id'] for r in ev if r['manifestation_id']==m}==set(a['sources'].split(',')),m
 assert ss[a['sources'].split(',')[0]]['country']==a['country'],m
assert set(ms)==set(keys(grab('cards_65'),'ID проявления'))
js=[json.loads(x) for x in (db/'business_problems.jsonl').read_text('utf8').splitlines()]
assert len(js)==148 and sum(len(x['cases']) for x in js)==208
scores=keys(grab('problem_scores'),'problem_id')
for k,r in scores.items():
 v=[a for a in grab('score_reasons') if a['problem_id']==k]
 w=sum(int(a['weight']) for a in v)
 assert w==int(r['weight_used']) and len(v)==sum(bool(r['q%02d'%i]) for i in range(1,14))
 if r['priority']: assert round(10*sum(int(a['weight'])*int(a['points']) for a in v)/w,1)==float(r['priority'])
econ=grab('problem_economics')
assert len(econ)==43 and len({a['problem_id'] for a in econ})==31
for e in econ:
 for key in ['low','high']:assert abs(float(e[key])*float(e['rub_per_unit'])-float(e['rub_'+key]))<0.00501
for e in grab('scenarios'):
 assert abs(float(e['amount'])-float(e['coefficient'])*float(e['base'])*float(e['duration'])/(365 if e['manifestation_id']=='R015' else 1))<0.00501
fl=list(Path('05_Rankings').glob('*.csv'))
assert len(fl)==42
for f in fl:
 rows=readcsv(f)
 for a in rows:
  if 'case_id' in a:assert ms[a['case_id']]['paid_signal']=='1'
  else:
   assert a['problem_id'] in p and float(a['score'])==float(p[a['problem_id']]['priority'])
   for m in a['cases'].split(', '):assert ms[m]['problem_id']==a['problem_id']
   assert set(a['source_ids'].split(', '))<=set(ss)
assert len(list(Path('04_Industry_Reports').glob('*.md')))==32
assert len(readcsv('06_Sources/URL_Check.csv'))==len(ss)
assert Path('06_Sources/Registry.csv').read_bytes()==(db/'sources.csv').read_bytes()
print('database ok')
book=load_workbook('02_Business_Problems.xlsx',data_only=True)
assert len(book.sheetnames)==25
assert all(sh.auto_filter.ref and sh.freeze_panes=='C6' and not any(c.data_type=='e' for c in sh._cells.values()) for sh in book)
for i,n in [(7,148),(8,208),(9,73),(10,70),(11,65),(12,52),(16,8),(18,23),(19,54),(20,187),(21,16),(22,572),(25,702)]:assert book.worksheets[i-1].max_row==n+5,i
assert abs(book.worksheets[1]['L9'].value-130/702)<1e-9
assert {c.hyperlink.target for c in book.worksheets[19]['D'] if c.hyperlink}=={r['url'] for r in ss.values()}
assert any(c.value=='Расхождение оценки, направление не установлено' for c in book.worksheets[11]['K'])
doc=Document('01_Executive_Summary_RU.docx')
pdf=PdfReader('01_Executive_Summary_RU.pdf')
assert len(pdf.pages)==9
txt=[a.extract_text() for a in pdf.pages]
print([len(t) for t in txt])
assert min(map(len,txt))>350
assert all(k in re.sub(r'\s','',txt[0]) for k in ['130из702','208','148','187','18,5%'])
assert '572' in txt[-1]
assert '148' in doc.tables[0].rows[-1].cells[4].text
assert len(re.findall(r'^\d+\. ',Path('01_Findings.md').read_text('utf8'),re.M))==40
html=Path('08_Dashboard/index.html').read_text('utf8')
assert '__DATA__' not in html and all(k in html for k in list(p)+list(ms))
assert 'Расхождение оценки, направление не установлено' in html
print('formats ok')
save('07_Methodology/Validation.md',"""# Контроль выпуска от 12 декабря 2026 года

| Проверка | Результат |
|---|---|
| SQLite | Контроль целостности пройден. Нарушений внешних ключей нет. Сверено число строк каждой из 14 таблиц с CSV. В представлении local_cases 208 строк. |
| Источники | 187 уникальных URL, 233 связи. У всех локальных карточек совпадают страна основной публикации и страна наблюдения. Доступность внешних страниц ограничена. |
| JSONL и CSV | Прочитаны 148 объектов с 208 вложенными карточками. Проверены ID, охват, гипотезы и размерности сводок. |
| Экономика | Проверены обе границы всех 43 валютных пересчётов и девять сценарных расчётов. Повторно рассчитаны веса и известные индексы. |
| Рейтинги | Прочитаны 42 файла, проверены ссылки на существующие ID механизмов, проявлений и публикаций. № 02 оставлен без строк из-за отсутствия сопоставимых долей. |
| Excel | 25 листов. Проверены фильтры, закрепление, сводные числа, 187 ссылок, кэш формул и отсутствие ячеек с кодом ошибки. |
| Word и PDF | Открыты оба формата. PDF содержит девять страниц. Проверен текст, сводные числа и отображение страниц. |
| Локальный HTML | Проверены 148 карточек, поиск, фильтры, сортировка, сравнение по 32 отраслям, 43 денежных значения и 702 строки охвата при блокировке внешних запросов. |
| Комплект | В корне архива есть README, список файлов и контрольные суммы SHA-256. Просмотр готовых отчётов не требует выполнения скриптов из work. |

Техническая проверка подтверждает согласованность представлений. Качество первичных свидетельств рассмотрено отдельно в материалах [сверки](Review_RU_KZ.md) и [ограничениях](Research_Limitations.md).
""")
dirs=['03_Database','04_Industry_Reports','05_Rankings','06_Sources','07_Methodology','08_Dashboard','work']
files=[Path(k) for k in ['README.md','01_Executive_Summary_RU.pdf','01_Executive_Summary_RU.docx','01_Findings.md','01_Operations.md','02_Business_Problems.xlsx']]
for d in dirs:
 for f in sorted(Path(d).iterdir()):
  if f.is_symlink() or not f.is_file() or f.name.startswith('~'):continue
  if d=='work' and (f.name in ['adjust.py','review_numbers.py'] or (f.suffix not in {'.md','.txt','.py','.html','.mjs','.ps1'} and f.name!='check.csv')):continue
  files.append(f)
s='# Файлы исследования\n\n[Начало работы](README.md) · [Контрольные суммы](SHA256SUMS.txt)\n'
for d in ['.']+dirs:
 s+='\n## '+('Основные материалы' if d=='.' else d)+'\n\n'
 for f in files:
  if str(f.parent)!=d:continue
  assert f.stat().st_size,f
  s+='- ['+f.name+']('+f.as_posix().replace(' ','%20')+')\n'
save('Files.md',s)
files.append(Path('Files.md'))
for f in files:
 if f.suffix not in ['.md','.txt','.html','.py','.csv','.mjs','.ps1']:continue
 body=f.read_text('utf-8-sig')
 if f.suffix=='.md':
  for path in re.findall(r'\]\(([^\)]+)\)',body):
   if path.startswith(('https:','http:','#')):continue
   obj=f.parent/unquote(path)
   if not obj.name=='SHA256SUMS.txt':assert obj.exists(),(f,path)
def digest(b):return hashlib.sha256(b).hexdigest()
hashes={f.as_posix():digest(f.read_bytes()) for f in sorted(files)}
save('SHA256SUMS.txt',''.join(v+'  '+k+'\n' for k,v in hashes.items()))
files.append(Path('SHA256SUMS.txt'))
zpath=Path('../SME1_2026-12-12.zip')
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for f in files:z.write(f,f.as_posix())
with zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()))==len(files)
 assert all(digest(z.read(n))==v for n,v in hashes.items())
 assert all('node_modules' not in name and 'preview/' not in name and not name.startswith('..') for name in z.namelist())
print('OK',zpath.resolve(),len(files),zpath.stat().st_size,digest(zpath.read_bytes()))

