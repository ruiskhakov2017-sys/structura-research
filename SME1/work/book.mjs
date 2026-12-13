import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const pages=JSON.parse(await fs.readFile('work/sheets.json','utf8'));
const wb=Workbook.create(),name="Helvetica Neue";
const addr=n=>n<=26?String.fromCharCode(64+n):"A"+String.fromCharCode(n+38);
for(const p of pages)wb.worksheets.add(p.name)
for(const [i,p] of pages.entries()){
 let sh=wb.worksheets.getItem(p.name); sh.showGridLines=false;
 const a=p.rows,n=a.length,l=a[0].length,end=addr(l+1),r=x=>sh.getRange(x);
 const widths=a[0].map((h,c)=>Math.max(c===0?19:15,Math.min(i===0?67:49,Math.max(...a.map(row=>String(row[c]??'').length)) *1.17 + 4),h.length+5))
 const body=sh.getRangeByIndexes(4,1,n,l);
 const area=sh.getRangeByIndexes(1,1,n+3,l);
 area.format.font={name,size:10,color:'#203849'};area.format.verticalAlignment='center'
 sh.tabColor=i===0?'#31796B':i<3||i===7||i===18?'#233B50':'#6993a0'
 r("A1:A5").format.columnWidth=2.83203125;r("A5").values=[["x"]];r("A5").format.font={name,size:10,color:"#BCBEC3"};
 r("B2").values=[[p.title]];r('B2:'+end+'2').format.borders={bottom:{style:'thin',color:'#91ADB9'}};
 r("B2").format.font={name,size:14,bold:true,color:"#233B50"};r("B2").format.rowHeight=23;
 r("B3").values=[[p.name]];r("B3").format.font={name,size:10,color:"#336B87"};
 if(i===19)for(const row of a.slice(1)){row[2]='Открыть источник';for(const c of [5,6])if(/^\d{4}-\d{2}-\d{2}$/.test(row[c]))row[c]=Math.floor(Date.parse(row[c])/86400000)+25569}
 body.values=a;body.format.wrapText=true;body.format.rowHeight=14;
 for(let c=0;c<l;c++){
  const rg=sh.getRangeByIndexes(5,c+1,n-1,1); rg.format.columnWidth=widths[c];
  if(a.slice(1).some(row=>typeof row[c]==='number')){rg.format.horizontalAlignment='right';rg.setNumberFormat(i===19&&[5,6].includes(c)?'dd.mm.yyyy':i===11&&c===6?'0.000000':i===11&&[4,5,7,8].includes(c)?'#,##0.00':i===1&&c===10?'0.0%':['priority','Индекс'].includes(a[0][c])?'0.0':'#,##0')}
  if(i===19&&c===2)rg.format.font={name,size:10,color:'#116C99',underline:'single'}
 }
 if(i===1)r('L6:L9').formulas=[6,7,8,9].map(k=>['=IFERROR(J'+k+'/K'+k+',"n.a.")'])
 if(i===11){for(const [col,inp] of [['I','F'],['J','G']])r(col+'6:'+col+(n+4)).formulas=a.slice(1).map((_,k)=>['=ROUND('+inp+(k+6)+'*$H'+(k+6)+',2)'])}
 let head=r("B5:"+end+"5");head.format.fill="#233B50";head.format.font={name,size:10,bold:true,color:'#FFFFFF'};head.format.horizontalAlignment="center";head.format.rowHeight=32;
 for(let k=1;k<n;k++){
  let h=1;
  for(let j=0;j<l;j++){const str=String(a[k][j]??'');let cnt=1,x=0;const limit=Math.floor(widths[j]*0.8);for(const wd of str.split(/\s+/)){if(x&&x+wd.length+1>limit){x=0;cnt++}cnt+=Math.floor(wd.length/limit);x+=wd.length%limit+1};h=Math.max(h,cnt)}
  if(h>1)sh.getCell(k+4,1).format.rowHeight=Math.min(395,14*h+5)
  if(k%2===0)sh.getRangeByIndexes(k+4,1,1,l).format.fill='#EFF5F7';
 }
 sh.freezePanes.freezeRows(5);
 console.log(i+1,p.name,n)
}
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'02 Сводная статистика'!B5:L9",include:'values,formulas',tableMaxRows:5,tableMaxCols:11,maxChars:800})).ndjson)
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:10},maxChars:250})).ndjson);
await (await SpreadsheetFile.exportXlsx(wb)).save('work/raw.xlsx');
for(const [i,p] of pages.entries()){
 const v=await wb.render({sheetName:p.name,range:'A1:'+addr(Math.min(6,p.rows[0].length+1))+'7',scale:1,format:'png'});
 await fs.writeFile('work/preview/s'+(i+1)+'.png',new Uint8Array(await v.arrayBuffer()))
}
