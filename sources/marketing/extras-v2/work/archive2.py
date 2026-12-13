from pathlib import Path
import hashlib,zipfile,os,csv,time,sys,io,collections
root=Path.cwd()
assert root.name=='STRUCTURA_II'
folder=Path('Stage_Marketing_Research')
out=root.parent/'STRUCTURA_II.zip'
tmp=root.parent/'STRUCTURA_II.ready.part'
manifest=Path('Реестр_SHA256.csv')
def files():
 for d in ['work','Stage_Marketing_Research']:
  for r,sub,ns in os.walk(d):
   sub[:]=[n for n in sub if n not in ['__pycache__','node_modules']]
   for n in ns:
    p=Path(r,n)
    if p.is_file()and not p.is_symlink()and not n.startswith('~$'):yield p,p.as_posix()
 for p in Path('../next').glob('*'):
  if p.is_file():yield p,'next/'+p.name
 for p in Path('.').glob('*'):
  if p.is_file()and p!=manifest:yield p,p.name
def archive():
 fast=['work/text/','work/render/','work/processed/','work/target/','work/routes/','Stage_Marketing_Research/13_Screenshots/']
 records=[];seen=set()
 def fill(z,early):
  paths=sorted([(p,t)for p,t in files()if t.startswith(tuple(fast))==early],key=lambda t:t[1])
  for i,(p,t)in enumerate(paths):
   assert t.casefold()not in seen and '..'not in t and not t.startswith('/'),t
   b=p.read_bytes()
   z.writestr('STRUCTURA_II/'+t,b,compress_type=zipfile.ZIP_STORED if p.suffix.lower()in ('.docx','.xlsx','.jpg','.png','.pdf')else zipfile.ZIP_DEFLATED,compresslevel=2)
   seen.add(t.casefold());records.append((t,len(b),hashlib.sha256(b).hexdigest()))
   if i%15000==0:print('part',early,i,len(paths),flush=True)
 if 'resume'not in sys.argv:
  assert not tmp.exists() and not out.exists()
  with zipfile.ZipFile(tmp,'x',allowZip64=True)as z:fill(z,True)
  with Path('../archive_tmp.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(records)
  print('cached',len(records),flush=True);return
 with Path('../archive_tmp.csv').open(encoding='utf-8-sig')as f:records=list(csv.reader(f))
 seen={r[0].casefold()for r in records}
 with zipfile.ZipFile(tmp,'a',allowZip64=True)as z:
  fill(z,False)
  with manifest.open('w',encoding='utf-8-sig',newline='')as f:
   wt=csv.writer(f);wt.writerow(['Путь','Байт','SHA-256']);wt.writerows(sorted(records,key=lambda item:item[0]))
  z.write(manifest,'STRUCTURA_II/'+manifest.name,compress_type=zipfile.ZIP_DEFLATED,compresslevel=3)
 print('verify',len(records),flush=True)
 with zipfile.ZipFile(tmp)as z:
  assert len(z.namelist())==len(set(z.namelist()))==len(records)+1
  assert z.testzip()is None
  names={u.split('/',1)[1]for u in z.namelist()}
  assert names=={t for p,t in files()}|{manifest.name}
 assert not out.exists();os.rename(tmp,out)
 print('zip',len(records)+1,out.stat().st_size,flush=True)
if __name__=='__main__':archive()