from base import *
archive=Path('../Stage_02_Solutions_2026-12-12.zip')
files=[p for p in Path('.').iterdir()if p.is_file()and p.name!='SHA256SUMS.txt'and not p.name.startswith('~')]
for a in [db,ind,tech,meth,pr]:
 files.extend(p for p in a.rglob('*')if p.is_file() and not p.name.startswith('~'))
files.extend(p for p in work.iterdir() if p.is_file() and p.suffix in ['.py','.mjs','.md','.html','.txt','.log','.ps1','.json'] and not p.name.endswith('widths.json'))
files=sorted(files,key=lambda x:x.as_posix())
assert len(files)==len(set(files))
write('SHA256SUMS.txt',''.join(hashed(p)+'  '+p.as_posix()+'\n' for p in files))
files.append(Path('SHA256SUMS.txt'))
prefix='Stage_02_Solutions/'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7)as z:
 for p in files:z.write(p,prefix+p.as_posix())
with zipfile.ZipFile(archive)as z:
 assert z.testzip() is None
 for p in files:assert hashlib.sha256(z.read(prefix+p.as_posix())).hexdigest()==hashed(p)
 print('OK',archive.resolve(),len(files),archive.stat().st_size,hashed(archive))

