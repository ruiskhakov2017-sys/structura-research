from base import *
from lxml import etree as ET
import textwrap, math
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as col
names={'01':'ПРОБЛЕМА_И_РЕШЕНИЕ','03':'Полная_база_решений','04':'Универсальные_решения','05':'Комплексные_продукты'}
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def patch(k):
 raw=work/(k+'raw.xlsx')
 if not raw.exists():raise RuntimeError('No '+k)
 out=Path(k+'_'+names[k]+'.xlsx');spec=json.loads(read(work/(k+'.json')));widths=json.loads(read(work/(k+'widths.json')))
 high=0;worst=[]
 with zipfile.ZipFile(raw)as a,zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED)as b:
  for f in a.namelist():
   data=a.read(f)
   hit=re.match(r'xl/worksheets/sheet(\d+).xml$',f)
   if hit:
    i=int(hit[1])-1;p=spec[i];arr=p['rows'];w=widths[i];n=len(arr);l=len(arr[0]);fix=p['fix']
    root=ET.fromstring(data);sd=root.find(ns+'sheetData')
    sv=root.find(ns+'sheetViews')
    if sv is None:
     sv=ET.Element(ns+'sheetViews');root.insert(0,sv)
    sv.clear();v=ET.SubElement(sv,ns+'sheetView',workbookViewId='0',zoomScale='85',zoomScaleNormal='85',showGridLines='0')
    xy=col(fix+1)+'2'; ET.SubElement(v,ns+'pane',xSplit=str(fix),ySplit='1',topLeftCell=xy,activePane='bottomRight',state='frozen')
    for pane,adr in [('topRight',col(fix+1)+'1'),('bottomLeft','A2'),('bottomRight',xy)]:ET.SubElement(v,ns+'selection',pane=pane,activeCell=adr,sqref=adr)
    cs=root.find(ns+'cols')
    if cs is None:cs=ET.Element(ns+'cols');root.insert(root.index(sd),cs)
    cs.clear()
    def height(s,width,head):
     limit=max(7,int(width*(.72 if head else .795))-(3 if head else 0))
     return sum(max(1,len(textwrap.wrap(x,width=limit,break_long_words=True,break_on_hyphens=False)))for x in str(s).split('\n'))
    for c in range(l):
     w[c]=max(18,w[c])
     maxlines=max(height(z[c],w[c],False)for z in arr[1:])
     while maxlines>21 and w[c]<135:
      w[c]+=8;maxlines=max(height(z[c],w[c],False)for z in arr[1:])
     ET.SubElement(cs,ns+'col',min=str(c+1),max=str(c+1),width=str(w[c]),customWidth='1')
    for row in sd.findall(ns+'row'):
     j=int(row.get('r'))-1;cnt=max(height(x,w[c],not j)for c,x in enumerate(arr[j]))
     h=max(51 if not j else 35,cnt*17+(11 if j else 14));high=max(h,high)
     if h>408:worst.append((p['name'],j,h))
     row.set('ht',str(min(408,h)));row.set('customHeight','1')
    af=root.find(ns+'autoFilter')
    if af is not None:root.remove(af)
    af=ET.Element(ns+'autoFilter',ref='A1:'+col(l)+str(n));root.insert(root.index(sd)+1,af)
    data=ET.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
   b.writestr(f,data)
 print(out,'max',high,'overflow',worst[:5],flush=True)
 assert not worst
 wb=load_workbook(out,read_only=True)
 assert wb.sheetnames==[p['name']for p in spec]
 mismatches=[];cells=0
 for sh,p in zip(wb,spec):
  rr=list(sh.values)
  assert len(rr)==len(p['rows']),(sh.title,len(rr))
  for j,(x,z) in enumerate(zip(rr,p['rows'])):
   assert len(x)==len(z)
   for c,(v,u) in enumerate(zip(x,z)):
    cells+=1
    if str(v if v!=None else '')!=str(u):mismatches.append((sh.title,j+1,c+1,str(v)[:70],str(u)[:70]))
 assert not mismatches,(len(mismatches),mismatches[:5])
 wb.close()
 msg=f'{out} · {len(spec)} листов · {cells} ячеек сверено · наибольшая высота {high} пт · превышений лимита 0'
 write(work/(k+'check.txt'),msg);print(msg,flush=True)
if __name__=='__main__':
 for k in sys.argv[1:] or names:patch(k)

