from evidence import *
from PIL import Image
from docx import Document
from pypdf import PdfReader
from zipfile import ZipFile
from lxml import etree as ET
import sqlite3,os,shutil
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def require(lst,k):
 assert len(lst)==len(set(r[k]for r in lst)),k
for rows,k in [(F,'id'),(S,'id'),(S,'file'),(A,'aid'),(H,'sid'),(P,'pid'),(P,'url'),(F,'title'),(w['original_ideas'],'idea')]:require(rows,k)
attempts=read(db/'attempts.csv')
assert {h['sid']for h in H}=={h['sid']for h in attempts}
assert len(A)==440 and len(H)==len({domain(r['url'])for r in H})==442
assert {r['aid']for r in A}=={p.stem for p in (root/'12_Agency_Reports').glob('*.md')}=={r['aid']for r in src}
ranks=read(db/'rankings.csv')
ver=read(pr/'Verification.csv')
assert set(M)=={r['id']for r in ver}and all(r['match']and 'Нужна'not in r['match']for r in ver)
assert all(M[r['finding']]['url']==r['url']for r in ranks)
assert len({r['list']for r in ranks})==18
assert len(F)==521 and all(len(r['scores'])==14 and all(0<a<=10 for a in r['scores']) for r in F)
for a in P+F:
 assert up.urlsplit(a['url']).scheme in ['http','https']and up.urlsplit(a['url']).hostname,a['url']
assert all(r['id']and r['url'] and r['adapt']and r['example']and r['quote']and r['description']and r['hypothesis'] for r in F)
assert len({(r['url'],r['title']) for r in F})==len(F)
assert len(w['original_ideas'])==290
art=root/'02_Визуальная_библиотека'
for f,var,lst in [('findings','FINDINGS',F),('screens','SCREENS',S)]:
 rawjs=(art/f'data/{f}.js').read_text('utf8').strip().removeprefix('window.'+var+'=').rstrip(';')
 assert [e['id']for e in json.loads(rawjs)]==[e['id']for e in lst]
print('Records OK',flush=True)
files={r['file']for r in S};shotdir=(root/'13_Screenshots').resolve()
for r in P:
 if r['firstShot']:assert r['firstShot']in files
for r in F:
 if r['filename']:assert any(x['file'].endswith('/'+r['filename']) and x['pid']==r['pid'] for x in S),r['id']
for r in read(db/'module_review.csv')+read(db/'price_review.csv')+read(db/'calculator_review.csv'):
 assert r['pid'] in pmap and pmap[r['pid']]['url']==r['url'] and (not r['shot']or r['shot']in files),r
hashes=collections.defaultdict(list)
for s in S:
 p=root/s['file'];assert p.parent.resolve()==shotdir
 with Image.open(p)as im:im.verify()
 hashes[hashlib.sha256(p.read_bytes()).hexdigest()].append(s)
duplicates=[dict(id=r['id'],pid=r['pid'],file=r['file'],same_as=items[0]['id'])for items in hashes.values() for r in items[1:]]
if duplicates:dump(pr/'Identical_Images.csv',duplicates)
reject=Path('work/rejected');reject.mkdir(exist_ok=True)
for f in shotdir.glob('*.jpg'):
 if '13_Screenshots/'+f.name not in files:
  assert f.resolve().parent==shotdir and not(reject/f.name).exists()
  shutil.move(str(f),str(reject/f.name))
print('Images',len(S),len(hashes),flush=True)
sheetcount=0;cells=0
for f in sorted(root.glob('*.xlsx')):
 with ZipFile(f)as z:
  assert z.testzip()is None;ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
  tabs=get(Path('work/books')/(f.stem+'.json'));sheetcount+=len(tabs)
  for n,t in enumerate(tabs,1):
   raw=ET.fromstring(z.read('xl/worksheets/sheet'+str(n)+'.xml'))
   assert len(raw.find(ns+'sheetData'))==len(t['rows'])+1
   assert raw.find(ns+'autoFilter') is not None
   links=raw.findall('.//'+ns+'hyperlink');cells+=len(links)
   if links:
    xml=ET.fromstring(z.read('xl/worksheets/_rels/sheet'+str(n)+'.xml.rels'))
    for el in xml:
     href=el.get('Target')
     if href.startswith('13_'):assert up.unquote(href) in files
 print(f.name[:2],len(tabs))
docs=[]
for f,g in zip(sorted(root.glob('*.docx')),sorted(root.glob('*.pdf'))):
 with ZipFile(f)as z:assert z.testzip()is None
 d=Document(f);pdf=PdfReader(g);a=sum('hyperlink' in e.reltype for e in d.part.rels.values());b=sum(len(page.get('/Annots',[]))for page in pdf.pages)
 assert a and b
 t=cleanquote(' '.join(p.extract_text()for p in pdf.pages));unmatched=[r.text[:50]for r in d.paragraphs if len(r.text)>35 and cleanquote(r.text) not in t]
 print('doc, pdf',len(d.paragraphs),len(pdf.pages),a,b,'unmatched',len(unmatched),unmatched[:2]);docs.append((len(d.paragraphs),len(pdf.pages),a,b))
for f in (root/'12_Agency_Reports').glob('*.md'):
 for rel in re.findall(r'\]\(\.\./(13_Screenshots/[^)]+)\)',f.read_text('utf8')):assert rel in files,(f,rel)
sql=sqlite3.connect(db/'marketing_research.sqlite')
assert sql.execute('pragma integrity_check').fetchone()==('ok',)
assert not sql.execute('pragma foreign_key_check').fetchall()
tabcount=sql.execute("select count(*)from sqlite_master where type='table'").fetchone()[0]
sql.close()
print('SQL',tabcount,'tabs',sheetcount,'links',cells)
Path('work/validated.json').write_text(json.dumps(dict(doc=docs,tabs=sheetcount,links=cells,hash=len(hashes),tables=tabcount,rated=len({r['finding'] for r in ranks}),rankings=len(ranks),duplicate=len(duplicates),queue=len(read(pr/'Page_Queue.csv')))),'utf8')
