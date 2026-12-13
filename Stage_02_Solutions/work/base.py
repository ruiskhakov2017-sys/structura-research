from pathlib import Path
import hashlib, json, sqlite3, csv, os, sys, re, zipfile, shutil, itertools, collections
from collections import defaultdict,Counter
os.chdir(Path(__file__).resolve().parents[1])
work=Path('work')
first=Path('../SME1')
src=first/'03_Database'
db=Path('08_Database')
meth=Path('11_Methodology')
tech=Path('10_Technical_Research')
pr=Path('12_Progress')
ind=Path('09_Industry_Reports')
for d in [work/'preview',db,meth,tech,pr,ind,db/'stage1']:d.mkdir(exist_ok=True,parents=True)
def read(p):return Path(p).read_text('utf-8-sig')
def write(p,s):Path(p).write_text(s,encoding='utf-8')
def hashed(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def output(p,rr,headers=None):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:
  x=csv.DictWriter(f,fieldnames=headers or list(rr[0]));x.writeheader();x.writerows(rr)
def keyed(rr,k):
 d={r[k]:r for r in rr}
 assert len(d)==len(rr),k
 return d
def grp(rr,k):
 d=defaultdict(list)
 for r in rr:d[r[k]].append(r)
 return d
def inp(n):
 local=db/'stage1'/(n+'.csv')
 return rows(local if local.exists() else src/(n+'.csv'))
def lines(name,n=None,partial=False):
 arr=[]
 if (work/name).exists():
  for l in read(work/name).splitlines():
   if not l.strip() or l.startswith('#'):continue
   a=[s.strip()for s in l.split('|')]
   if n and len(a)!=n:
    if not partial:raise RuntimeError((name,len(a),l[:120]))
    continue
   arr.append(a)
 return arr
def join(v,sep=', '):return sep.join(dict.fromkeys(str(x)for x in v))
def mdtab(cols,rr):
 return '| '+' | '.join(cols)+' |\n|'+'---|'*len(cols)+'\n'+''.join('| '+' | '.join(str(x).replace('|','/').replace('\n',' ') for x in r)+' |\n' for r in rr)+'\n'
C={'RU':'Россия','KZ':'Казахстан','BY':'Беларусь'}
P=keyed(inp('problems'),'problem_id');M=keyed(inp('problem_manifestations'),'manifestation_id')
cards=keyed(inp('cards_65'),'ID проявления');S=keyed(inp('sources'),'source_id');I=keyed(inp('industries'),'industry_id')
F=keyed(inp('company_profiles'),'type_id');eco=grp(inp('problem_economics'),'manifestation_id')
H=inp('hypotheses');nd='Нет подтверждённых данных'
assert set(M)==set(cards) and len(M)==208 and len(P)==148
def progress(phase):
 good=set()
 for cc in 'RKB':good.update(l[0]for l in lines(cc+'.txt',12,True) if l[0] in M)
 pset={p for p in P if all(m in good for m,a in M.items()if a['problem_id']==p)}
 s=f'{phase}. Сохранено описаний по эпизодам {len(good)} из {len(M)}. Все эпизоды разобраны для {len(pset)} из {len(P)} базовых проблем.'
 with open(pr/'Research_Log.md','a',encoding='utf-8') as f:f.write('\n* 12.12.2026 — '+s+'\n')
 write(pr/'Research_Progress.md','# Статус второго этапа\n\n'+s+'\n\n'+mdtab(['Страна','Разобрано','Всего'],[[C[c],sum(m in good and a['country']==c for m,a in M.items()),sum(a['country']==c for a in M.values())]for c in C]))
 write(pr/'Coverage_Report.md','# Проверка полноты\n\n'+s+'\n\nКонтроль обоснований и выгрузок отражён отдельно в Coverage_and_Quality_Report.md после выпуска.')
 write(pr/'Remaining_Tasks.md','# Открытые вопросы\n\nЭпизоды без описания — '+(join(sorted(set(M)-good)) or 'нет')+'.\n\nМеханизмы с пропусками — '+(join(sorted(set(P)-pset)) or 'нет')+'.\n\nПроверить источники и границы, связность, выгрузки и интерфейс. Фактические поля и права каждой компании требуют проверки.')
 write(pr/'Continue_Research.md','# Продолжение\n\nНачать с work/Brief.txt и work/assignment.md. Использовать только чтение SME1. См. реестр ID в ID_Register.csv. Бизнес-логика находится в work/R.txt, K.txt и B.txt. Дозаписывать только пропуски. Для фиксации состояния использовать python work/base.py с названием шага.\n')
 output(pr/'ID_Register.csv',[dict(id=x,level=t,processed=int(x in ok))for t,g,ok in [('mechanism',P,pset),('manifestation',M,good)]for x in g])
 print(s,flush=True)
if __name__=='__main__':progress(sys.argv[1])

