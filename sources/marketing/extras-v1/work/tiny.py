from PIL import Image,ImageDraw
from pathlib import Path
for name,folder,spec,w,h,n in [('pdf','reports','*.png',170,225,7),('xls','previews','01-*.png',180,109,6)]:
 files=sorted(Path('work/'+folder).glob(spec)); pic=Image.new('RGB',(n*w,((len(files)+n-1)//n)*h),'#dddddd')
 for j,f in enumerate(files):
  im=Image.open(f);im.thumbnail((w-3,h-3));pic.paste(im,(j%n*w,j//n*h))
 pic.save('work/'+name+'tiny.jpg',quality=92)
