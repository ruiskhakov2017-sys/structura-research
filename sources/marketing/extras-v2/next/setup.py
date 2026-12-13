from pathlib import Path
import shutil,json,os
root=Path('STRUCTURA_II');d=root/'work';d.mkdir(exist_ok=True)
for p in Path('work').iterdir():
 if p.is_file()and(p.suffix in ['.py','.cjs','.mjs','.txt','.jsonl']or p.name in ['checks.json','audit.json','price.json','cand.json']):shutil.copyfile(p,d/p.name)
for f in ['routes','probes','probes2','probes3','target','faq','books','reports','previews','text','render','processed']:
 q=d/f;q.mkdir(exist_ok=True)
 if f in ['books','previews','reports']:continue
 for p in (Path('work')/f).glob('*.json'):shutil.copyfile(p,q/p.name)
print('ok',flush=True)
