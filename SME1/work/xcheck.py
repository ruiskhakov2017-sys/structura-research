import sys, csv, json, zipfile,subprocess, re
from pathlib import Path
from lxml import etree as ET
from openpyxl.utils import get_column_letter as letter
from PIL import Image
sk=Path(sys.argv[1])/'container_tools'
q='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
rs='{http://schemas.openxmlformats.org/package/2006/relationships}'
pages=json.load(open('work/sheets.json',encoding='utf-8'))
out='02_Business_Problems.xlsx'
roles=[];flags=[]
with zipfile.ZipFile('work/raw.xlsx') as z,zipfile.ZipFile(out,'w',8) as zz:
 for f in z.namelist():
  v=z.read(f)
  if re.fullmatch(r'xl/worksheets/sheet\d+.xml',f):
   root=ET.fromstring(v);k=int(re.search(r'(\d+)\.xml',f)[1]);page=pages[k-1];sh=page['name'];data=page['rows'];n=len(data)+4;last=letter(1+len(data[0]))
   roles.extend(['--print-output' if k==2 else '--print-support' if k in (1,24) else '--print-input',sh])
   flags.extend(['--gutter',sh+'!A','--title',sh+'!B2:'+last+'2'])
   views=root.find(q+'sheetViews')
   if views is None:views=ET.Element(q+'sheetViews');root.insert(root.index(root.find(q+'cols')),views)
   views.clear();sv=ET.SubElement(views,q+'sheetView',showGridLines='0',workbookViewId='0',zoomScale='90')
   ET.SubElement(sv,q+'pane',xSplit='2',ySplit='5',topLeftCell='C6',activePane='bottomRight',state='frozen')
   ET.SubElement(sv,q+'selection',pane='bottomRight',activeCell='C6',sqref='C6')
   ix=root.index(root.find(q+'sheetData'))+1
   root.insert(ix,ET.Element(q+'autoFilter',ref=f'B5:{last}{n}'))
   if k==20:
    links=ET.Element(q+'hyperlinks');rels=ET.Element(rs+'Relationships',nsmap={None:rs[1:-1]})
    for j,line in enumerate(data[1:],6):
     rid='rId'+str(j)
     ET.SubElement(links,q+'hyperlink',{'ref':'D'+str(j),'{'+rel+'}id':rid,'tooltip':str(line[1])[:180]})
     ET.SubElement(rels,rs+'Relationship',Id=rid,Type=rel+'/hyperlink',TargetMode='External',Target=line[2])
    root.insert(ix+1,links)
    zz.writestr('xl/worksheets/_rels/sheet20.xml.rels',ET.tostring(rels,encoding='utf-8',xml_declaration=True))
   v=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  zz.writestr(f,v)
for fname,params in [('set_default_font',['--middle']+roles),('set_default_font',['--middle']+roles),('check_style',['--middle']+roles+flags),('check_formulas',[]),('check_worksheet_order',[])]:
 info=subprocess.run([sys.executable,'-c','import os,sys,runpy;os.fchmod=getattr(os,"fchmod",lambda f,m:None);sys.path.insert(0,os.path.dirname(sys.argv[1]));sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name="__main__")',str(sk/(fname+'.py')),out]+params,capture_output=True)
 Path('work/'+fname+'.log').write_bytes(info.stdout+info.stderr);print(fname,info.returncode,(info.stdout+info.stderr).decode('utf-8','replace')[:400])
from openpyxl import load_workbook
book=load_workbook(out,data_only=True)
for pg,sh in zip(pages,book):
 assert sh.freeze_panes=='C6' and sh.auto_filter.ref and len(pg['rows'])+4==sh.max_row
assert len(book.sheetnames)==25
for j,r in enumerate(pages[19]['rows'][1:],6):assert book.worksheets[19]['D'+str(j)].hyperlink.target==r[2]
for j,r in enumerate(pages[11]['rows'][1:],6):
 for c,t in [('I',7),('J',8)]:assert abs(book.worksheets[11][c+str(j)].value-r[t])<0.01
print('ratio',book.worksheets[1]['L9'].value)
for start in [1,11,21]:
 canvas=Image.new('RGB',(1280,5*216),'#EEE')
 for j in range(start,min(26,start+10)):
  im=Image.open('work/preview/s'+str(j)+'.png');im.thumbnail((630,210));canvas.paste(im,((j-start)%2*640,(j-start)//2*216))
 canvas.save('work/preview/set'+str(start)+'.png')

