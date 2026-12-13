from pathlib import Path
import os,hashlib,csv,shutil,collections,re,zipfile,urllib.parse,io
from lxml import html
from pypdf import PdfReader
root=Path.cwd()
top='STRUCTURA/'
target=root/'STRUCTURA_Все_материалы.zip'
part=root/'STRUCTURA_Все_материалы.zip.part'
manifest=Path('Реестр_SHA256.csv')
assert not part.exists() and not target.exists()
members=[Path('00_Открыть.html'),Path('Stage_Marketing_Research.zip')]
for base in ('Обзор','Stage_Marketing_Research','work'):
 for dp,dirs,files in os.walk(base):
  if dp=='work':dirs[:]=[d for d in dirs if d!='node_modules']
  for d in dirs:assert not (Path(dp)/d).is_symlink()
  for f in files:
   p=Path(dp,f)
   assert p.resolve().is_relative_to(root)and not p.is_symlink()and'node_modules'not in p.parts
   members.append(p)
assert len(members)==len({p.as_posix().casefold()for p in members})
members.sort(key=lambda p:(0 if p.name=='00_Открыть.html' else 1 if p.parts[0]=='Обзор'else 2,p.as_posix()))
all_paths=set(members+[manifest]);hrefs=0
for f in [Path('00_Открыть.html'),*Path('Обзор').glob('*.html')]:
 doc=html.fromstring(f.read_text('utf8'))
 for link in doc.xpath('//a/@href'):
  if link.startswith(('http://','https://','#')):continue
  t=Path(os.path.normpath(f.parent/urllib.parse.unquote(link.split('#')[0])))
  assert t in all_paths or (t.is_dir()and any(q.is_relative_to(t) for q in members)),(f,link)
  hrefs+=1
src=Path('Обзор/Ответ_из_чата.md').read_text('utf8')
orig=re.findall(r'\]\((https?://[^)]+)\)',src)
assert len(orig)==100
r=PdfReader('Обзор/Ответ.pdf')
links=[annot.get_object().get('/A',{}).get('/URI')for page in r.pages for annot in page.get('/Annots',[])]
assert collections.Counter(links)==collections.Counter(orig),(set(orig)-set(links),set(links)-set(orig))
assert len(r.pages)==12 and len(PdfReader('Обзор/Дальнейшее_исследование.pdf').pages)==2
with zipfile.ZipFile('Stage_Marketing_Research.zip')as z:
 assert {p.as_posix()for p in members if p.parts[0]=='Stage_Marketing_Research'}==set(z.namelist())
 assert z.testzip()is None
print('Prechecks',len(members),hrefs,collections.Counter(p.parts[0]for p in members),flush=True)
files=[]
with zipfile.ZipFile(part,'x',zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True)as z:
 for i,p in enumerate(members):
  name=p.as_posix();entry=zipfile.ZipInfo.from_file(p,top+name)
  if p.suffix.lower() not in ('.jpg','.png','.pdf','.xlsx','.docx','.zip'):entry.compress_type=zipfile.ZIP_DEFLATED
  h=hashlib.sha256();size=0
  with z.open(entry,'w')as dst,p.open('rb') as f:
   while chunk:=f.read(1024*1024):h.update(chunk);dst.write(chunk);size+=len(chunk)
  assert size==p.stat().st_size
  files.append([name,size,h.hexdigest()])
  if i%10000==0:print('Written',i,flush=True)
 with manifest.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow(['Путь в папке STRUCTURA','Размер в байтах','SHA-256']);w.writerows(files)
 z.write(manifest,top+manifest.name)
print('Checking all stored files',flush=True)
with zipfile.ZipFile(part)as z:
 assert len(z.infolist())==len(members)+1
 assert z.read(top+manifest.name)==manifest.read_bytes()
 for name,size,digest in files:
  h=hashlib.sha256()
  with z.open(top+name) as f:
   while chunk:=f.read(1024*1024):h.update(chunk)
  assert h.hexdigest()==digest,name
 print('Verified CRC, SHA256, files, MB',len(z.infolist()),round(part.stat().st_size/1e6,2),flush=True)
part.rename(target)
print(target, target.stat().st_size,flush=True)
