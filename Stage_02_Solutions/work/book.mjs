import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const addr=n=>n<=26?String.fromCharCode(64+n):"A"+String.fromCharCode(n+38);
for(const prefix of process.argv.slice(2)){
 const pages=JSON.parse(await fs.readFile('work/'+prefix+'.json','utf8')), wb=Workbook.create();
 for(const p of pages)wb.worksheets.add(p.name);
 for(const [i,p]of pages.entries()){
 const sh=wb.worksheets.getItem(p.name),a=p.rows,l=a[0].length,n=a.length,cl=p.split;
 sh.showGridLines=false;sh.tabColor=i===0?'#006C65':i%2?'#254054':'#578C90';
 const body=sh.getRangeByIndexes(0,0,n,l);
 body.values=a;body.format.wrapText=true;body.format.verticalAlignment='center';
 body.format.font={name:'Calibri',size:11,color:'#213B4A'};
 const widths=a[0].map((h,j)=>Math.max(14,Math.min(72,Math.max(...a.slice(1).map(row=>String(row[j]).length))*0.63+9),Math.min(35,h.length*.7+5)));
 if(prefix==='01'&&i===0)widths.splice(0,16,18,26,29,46,61,55,72,48,31,53,28,21,17,26,26,22);
 if(prefix==='01'&&i===1)widths.splice(0,5,25,29,45,57,51);
 for(let c=0;c<l;c++)sh.getRangeByIndexes(0,c,n,1).format.columnWidth=widths[c];
 for(let k=0;k<2;k++){
  const h=sh.getRangeByIndexes(0,k?cl:0,1,k?l-cl:cl);h.format.fill=k?'#066962':'#223E55';
  h.format.font={name:'Calibri',size:11,color:'#FFFFFF',bold:true};
 }
 sh.getRangeByIndexes(0,0,1,l).format.rowHeight=60;
 sh.getRangeByIndexes(1,0,n-1,p.fix).format.font={name:'Calibri',size:11,bold:true,color:'#204F60'};
 sh.getRangeByIndexes(1,0,n-1,l).format.rowHeight=105;
 for(let j=2;j<n;j+=2)sh.getRangeByIndexes(j,0,1,l).format.fill='#EEF5F5';
 sh.freezePanes.freezeRows(1);
 p.widths=widths;
 }
 console.log(prefix,(await wb.inspect({kind:'table',range:"'"+pages[0].name+"'!A1:E3",include:'values,formulas',tableMaxRows:3,tableMaxCols:5,maxChars:240})).ndjson);
 console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:5},maxChars:250})).ndjson);
 await fs.writeFile('work/'+prefix+'widths.json',JSON.stringify(pages.map(p=>p.widths)));
 await (await SpreadsheetFile.exportXlsx(wb)).save('work/'+prefix+'raw.xlsx');
 console.log('saved',prefix);
 for(const i of [0,...(prefix==='01'?[1]:[])]){
 const v=await wb.render({sheetName:pages[i].name,range:'A1:E4',scale:.78,format:'png'});
 await fs.writeFile('work/preview/'+prefix+'sheet'+i+'.png',new Uint8Array(await v.arrayBuffer()));}
}
