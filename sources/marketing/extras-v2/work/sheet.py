from PIL import Image,ImageDraw,ImageStat
import sys,math
from pathlib import Path
src=Path('Stage_Marketing_Research/13_Screenshots')
files=[src/(f.replace('/','-')+'.jpg') for f in sys.argv[1:]]
if len(files)==1 and files[0].stem=='previews':files=sorted(Path('work/previews').glob('*.png'))
if len(files)==1 and files[0].stem=='reports':files=sorted(Path('work/reports').glob('*.png'))
if len(files)==1 and files[0].stem=='priority':files=[src/f for f in Path('work/priority.txt').read_text('utf8').splitlines()]
w,h=(380,236) if len(files)<=45 else (250,155)
if files and 'reports' in str(files[0]):w,h=400,520
n=4 if len(files)<=45 else 6
board=Image.new('RGB',(n*w,math.ceil(len(files)/n)*(h+18)),'#d7e1e9')
draw=ImageDraw.Draw(board)
for i,p in enumerate(files):
 x=i%n*w;y=i//n*(h+18)
 if not p.exists():continue
 im=Image.open(p).convert('RGB');im.thumbnail((w-3,h));board.paste(im,(x,y))
 draw.text((x+3,y+h),p.stem,fill='black')
board.save('work/sheet.jpg',quality=90)
