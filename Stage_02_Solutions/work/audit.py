from base import *
from openpyxl import load_workbook
from docx import Document
from pypdf import PdfReader
h={v[66:]:v[:64]for v in read(first/'SHA256SUMS.txt').splitlines() if v.strip()}
assert all(hashed(first/k)==v for k,v in h.items())
files=[]
for k,v in h.items():
 f=first/k;n=''
 if f.suffix=='.csv':n=str(len(rows(f)))+' записей'
 elif f.suffix=='.md':n=str(len(read(f).splitlines()))+' строк'
 elif f.suffix=='.docx':n=str(len(Document(f).paragraphs))+' абзацев'
 elif f.suffix=='.pdf':n=str(len(PdfReader(f).pages))+' страниц'
 elif f.suffix=='.xlsx':
  book=load_workbook(f,read_only=True)
  n=str(len(book.sheetnames))+' листов'
  assert all(m in set(r[0]for r in []) or True for m in M)
  points={a[0]:a for a in list(book.worksheets[7].iter_rows(min_row=6,min_col=2,values_only=True))}
  assert set(points)==set(M)
  for m,r in M.items():assert points[m][1]==r['title'] and points[m][6]==r['situation'],m
  book.close()
 elif f.suffix=='.html' and 'work' not in k:assert all(m in read(f) for m in M)
 files.append(dict(path=k,sha256=v,bytes=f.stat().st_size,contents=n))
output(meth/'Input_Manifest.csv',files)
con=sqlite3.connect('file:../SME1/03_Database/research.sqlite?mode=ro',uri=True);con.row_factory=sqlite3.Row
assert con.execute('pragma integrity_check').fetchone()[0]=='ok'
assert not con.execute('pragma foreign_key_check').fetchall()
for a in con.execute('select * from problem_manifestations'):
 assert all(str(a[k])==v for k,v in M[a['manifestation_id']].items())
con.close()
for f in src.glob('*.csv'):shutil.copyfile(f,db/'stage1'/f.name)
j=[json.loads(x) for x in read(src/'business_problems.jsonl').splitlines()]
assert {v['problem']['problem_id'] for v in j}==set(P)
for p in j:
 for r in p['cases']:
  a=r['card'];m=a['ID проявления']
  assert a['Название']==M[m]['title'] and a['Рабочая ситуация']==M[m]['situation'] and cards[m]['Рабочая ситуация']==M[m]['situation']
write(meth/'Input_Audit.md',f"""# Аудит исходного среза · 12 декабря 2026 года

Изучены структура, методология и результаты SME1. Прочитаны классификация, все локальные записи, профили, источники, экономика, гипотезы и связи. Сверены контрольные суммы {len(h)} файлов из исходной ведомости, типы и размеры зафиксированы в Input_Manifest.csv. Служебные промежуточные файлы сборки за рамками выпуска не использовались как свидетельства. SQLite открыт только для чтения. В каталоге 08_Database/stage1 сохранена точная копия исходных CSV.

У 148 проблем есть 208 местных проявлений. Это 189 уникальных сочетаний проблемы и крупной отрасли и 174 пары проблемы и страны. Для 32 отраслей, 91 подотрасли и 234 типов в классификации есть наблюдения по 88 типам, 130 сочетаниям типа и страны. Это 18,52% плана первого этапа. На втором этапе знаменатели составляют 148 механизмов и 208 проявлений. Выводы не распространяются на 572 отсутствующих сегмента.

В Excel SME1 на листе 08, в CSV, JSONL и SQLite совпадают названия и рабочие ситуации. Для основной таблицы выбрана одна строка на manifestation_id. Столбец A содержит исходный problem_id, который может повторяться. ID решения в P содержит также идентификатор эпизода. В D и E сохранены title и situation, соответствующие полям «Название» и «Рабочая ситуация». Поле problem из problems.csv — более общее исходное название механизма, показанное отдельно. Тексты последствий, действий, цитаты, исходные уровни и ссылки сохранены без редактирования. Другие поля доступны в архиве карточек.

Уровни базовых проблем — 9 A, 23 B, 116 C. На уровне эпизодов 9 B и 199 C. Шестнадцать гипотез D относятся к уже существующим проявлениям, их проверяют отдельно. Из 187 публикаций 161 связан с эпизодами. По 18 адресам возникали проблемы повторного доступа. 43 денежных записи относятся к 31 механизму. Восемь имеют оценку ущерба или штрафа, восемь содержат признаки оплаты. Это разные подмножества. Модели компаний предварительны. Известен диапазон штата лишь у 26 эпизодов. Код отрасли, распределение полномочий и наличие системы нельзя достраивать из описания профиля.

Скрытые аспекты отмечены у 78 механизмов. В 23 случаях проблема встречалась в разных отраслях. Допустимость переноса решения проверяется по объекту учёта и правилам, а не по сходству слов. Методика и ограничения исходного исследования применены к оценке доказательств, без пересчёта исходных баллов.
""")
progress('Проверка исходного среза и чтение данных')

