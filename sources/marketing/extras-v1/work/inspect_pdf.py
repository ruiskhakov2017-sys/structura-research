from pathlib import Path
import subprocess
from pypdf import PdfReader
from PIL import Image,ImageDraw
imgs=[]
for n,name in enumerate(['Ответ','Дальнейшее_исследование']):
 f=Path('Обзор')/(name+'.pdf');r=PdfReader(f);a=[]
 subprocess.run(['pdftoppm','-scale-to','630','-png',str(f),'work/reports/new'+str(n)],check=True)
 for i,p in enumerate(r.pages):
  t=' '.join((p.extract_text()or'').split());print(i+1,len(t),t[:35],t[-50:])
  for z in p.get('/Annots',[]):
   u=z.get_object().get('/A',{}).get('/URI')
   if u:a.append(u)
 print('links',len(a),len(set(a)))
 imgs.extend(sorted(Path('work/reports').glob('new'+str(n)+'-*.png'),key=lambda f:int(f.stem.split('-')[-1]))[:len(r.pages)])
pic=Image.new('RGB',(1100,310*((len(imgs)+4)//5)),'#c7d4d7')
for i,f in enumerate(imgs):
 im=Image.open(f);im.thumbnail((216,306));pic.paste(im,(i%5*220,(i//5)*310))
pic.save('work/readpreview.jpg',quality=90)
