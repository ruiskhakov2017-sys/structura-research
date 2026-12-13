from pathlib import Path
import re,csv,json,hashlib,collections
from urllib.parse import urlparse
root=Path('Stage_Marketing_Research')
for n in ['02_Визуальная_библиотека/screenshots','02_Визуальная_библиотека/data','12_Agency_Reports','13_Screenshots','14_Database','15_Methodology','16_Progress']:
 (root/n).mkdir(exist_ok=True,parents=True)
base=Path(r'C:\Users\ruisk\.gemini\antigravity\scratch\code_reading\agencies_wave2_research')
src=[]
def savecsv(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
inventory=[]
for p in base.rglob('*'):
 if not p.is_file():continue
 b=p.read_bytes()
 t=b.decode('utf-8-sig',errors='replace')
 inventory.append(dict(path=str(p.relative_to(base)),size=len(b),sha256=hashlib.sha256(b).hexdigest(),head=t[:120].split('\n')[0],urls=len(re.findall(r'https?://',t))))
savecsv(root/'15_Methodology/source_files.csv',inventory)
for p in [base/'00_EXCLUDED_47_AGENCIES.md',*sorted(base.glob('*/00_agencies_list.md'))]:
 lines=p.read_text('utf-8-sig').splitlines()
 for k,line in enumerate(lines,1):
  if p.parent==base:
   m=re.match(r'(\d+)\. \*\*(.+?)\*\* — (.+)',line)
   if not m:continue
   n,name,col=m.groups();country=col.split(' (')[-1].strip(')')
   aid='W1-'+n.zfill(2)
  else:
   if not re.match(r'\| \*\*\d+',line):continue
   n,name,col=[x.strip().strip('*') for x in line.split('|')[1:4]]
   aid='W2-'+p.parent.name[:2]+'-'+n.zfill(2)
   country=lines[0].split(' — ')[0].strip('# ')
  urls=list(dict.fromkeys(re.findall(r'https?://[^\s\x60<>)\]]+',col)))
  if len(urls)!=1: print(aid,col)
  src.append(dict(aid=aid,originalID=n,agency=name.replace(chr(96),''),country=country,source=str(p.relative_to(base)),line=k,original=col,urls=urls))
print(len(src),len(set(x['aid'] for x in src)))
Path('work/audit.json').write_text(json.dumps(src,ensure_ascii=False),'utf-8')
d=collections.defaultdict(list)
for a in src:
 for u in a['urls']:d[urlparse(u).hostname.removeprefix('www.')].append(a['aid'])
print(len(d),[(k,v) for k,v in d.items() if len(v)>1])
savecsv(root/'14_Database/source_agencies.csv',src)
