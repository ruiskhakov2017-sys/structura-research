from pathlib import Path
import sys,json,re,zipfile,subprocess,textwrap,math
from lxml import etree as E
from urllib.parse import quote
root=Path('Stage_Marketing_Research')
scripts=Path('C:/Users/ruisk/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1210.11222/skills/spreadsheets/container_tools')
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
pkg='{http://schemas.openxmlformats.org/package/2006/relationships}'
def xml(t):return E.tostring(t,encoding='UTF-8',xml_declaration=True,standalone=True)
def insertbefore(t,node,after):
 for x in t:
  if E.QName(x).localname in after:t.insert(t.index(x),node);return
 t.append(node)
def check(path,tabs):
 roles=[field for t in tabs for field in ('--print-support',t['name'])]
 for tool,args in [('set_default_font',['--middle']+roles),('check_style',['--middle']+roles),('check_formulas',[]),('check_worksheet_order',[])]:
  compat="import os,runpy,sys;sys.argv=sys.argv[1:];sys.path.insert(0,os.path.dirname(sys.argv[0]));os.fchmod=getattr(os,'fchmod',lambda fd,mode: None);runpy.run_path(sys.argv[0],run_name='__main__')"
  r=subprocess.run([sys.executable,'-X','utf8','-c',compat,str(scripts/(tool+'.py')),str(path),*args],capture_output=True,encoding='utf8')
  Path('work/'+path.name[:2]+'-'+tool+'.log').write_text(r.stdout+r.stderr,'utf8')
  print(path.name[:2],tool,r.returncode,(r.stdout+r.stderr)[-230:],flush=True)
def build(no):
 src=Path('work/'+no+'.xlsx');tablefile=next(Path('work/books').glob(no+'_*.json'))
 tabs=json.loads(tablefile.read_text('utf8'));links=json.loads(Path('work/'+no+'-links.json').read_text('utf8'))
 path=root/(tablefile.stem+'.xlsx')
 with zipfile.ZipFile(src) as f,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for name in f.namelist():
   data=f.read(name);m=re.match('xl/worksheets/sheet(\\d+).xml$',name)
   if m:
    i=m[1];t=tabs[int(i)-1];sheet=E.fromstring(data);views=sheet.find(ns+'sheetViews')
    if views is None:
     views=E.Element(ns+'sheetViews');insertbefore(sheet,views,['sheetFormatPr','cols','sheetData'])
    view=views.find(ns+'sheetView')
    if view is None:view=E.SubElement(views,ns+'sheetView',workbookViewId='0')
    for ch in list(view):
     if E.QName(ch).localname in ['selection','pane']:view.remove(ch)
    x=2 if len(t['columns'])>=8 else 1
    view.set('zoomScale','85')
    view.insert(0,E.Element(ns+'pane',xSplit=str(x),ySplit='1',topLeftCell=chr(65+x)+'2',activePane='bottomRight',state='frozen'))
    mref='A1:'+chr(64+len(t['columns']))+str(len(t['rows'])+1)
    if sheet.find(ns+'autoFilter') is None:insertbefore(sheet,E.Element(ns+'autoFilter',ref=mref),['mergeCells','conditionalFormatting','dataValidations','hyperlinks','printOptions','pageMargins','pageSetup','drawing','extLst'])
    if i in links:
     block=E.Element(ns+'hyperlinks');r=E.Element(pkg+'Relationships',nsmap={None:pkg[1:-1]})
     for j,(cell,target) in enumerate(links[i].items(),1):
      if target.startswith('13_Screenshots/'):assert (root/target).is_file(),target
      rid='rId'+str(j);a=E.SubElement(block,ns+'hyperlink',ref=cell);a.set('{'+rel+'}id',rid)
      E.SubElement(r,pkg+'Relationship',Id=rid,Type=rel+'/hyperlink',Target=quote(target,safe=':/?&=.%_-~+#@,()'),TargetMode='External')
     insertbefore(sheet,block,['printOptions','pageMargins','pageSetup','headerFooter','drawing','extLst'])
     z.writestr('xl/worksheets/_rels/sheet'+i+'.xml.rels',xml(r))
    for j,row in enumerate(sheet.find(ns+'sheetData')):
     values=t['rows'][j-1] if j else t['columns']
     lines=1
     for k,v in enumerate(values):
      if chr(65+k)+str(j+1) in links.get(i,{}):v='Открыть снимок'
      if not isinstance(v,str) or not v:continue
      width=max(7,int(t['widths'][k]*.84)-(4 if not j else 0))
      lines=max(lines,sum(max(1,len(textwrap.wrap(text,width=width))) for text in v.splitlines()))
     row.set('ht',str(min(402,max(43 if not j else 30,lines*15+9))));row.set('customHeight','1')
    data=xml(sheet)
   z.writestr(name,data)
 check(path,tabs)
 with zipfile.ZipFile(path) as f:
  assert not f.testzip()
  for i,t in enumerate(tabs,1):
   w=E.fromstring(f.read('xl/worksheets/sheet'+str(i)+'.xml'))
   assert w.find('.//'+ns+'pane') is not None and w.find(ns+'autoFilter') is not None
   assert len(w.find(ns+'sheetData'))==len(t['rows'])+1
   assert len(w.findall('.//'+ns+'hyperlink'))==len(links.get(str(i),{}))
for n in sys.argv[1:]:build(n)
