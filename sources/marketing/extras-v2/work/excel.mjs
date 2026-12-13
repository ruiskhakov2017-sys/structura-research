import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const name=(await fs.readdir('work/books')).find(t=>t.startsWith(process.argv[2]+'_'));
const tabs=JSON.parse(await fs.readFile('work/books/'+name,'utf8'));
await fs.mkdir('work/previews',{recursive:true});
const wb=Workbook.create();
const letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const links={};
for(const [idx,tab] of tabs.entries()){
 const sh=wb.worksheets.add(tab.name);
 sh.showGridLines=false;
 sh.freezePanes.freezeRows(1);
 const n=tab.columns.length;
 const last=letters[n-1];
 const data=tab.rows.map((row,i)=>row.map((v,j)=>{
 if(typeof v!=='string')return v;
 v=v.replace(/[\x00-\x08\x0B\x0C\x0E-\x1F]/g,'').trim();
 if(/^(https?:\/\/|\.\.\/13_Screenshots\/|13_Screenshots\/)/i.test(v)&&!v.includes(' ')){
  const rel=v.replace(/^\.\.\//,'');
  (links[idx+1]??={})[letters[j]+(i+2)]=rel;
  return rel.startsWith('http')?'Открыть сайт':'Открыть снимок';
 }
 return v.startsWith('=')?"'"+v:v;
 }));
 const values=[tab.columns,...data];
 let region=sh.getRangeByIndexes(0,0,values.length,n);
 region.values=values;
 region.format.font={name:'Helvetica Neue',size:10,color:'#20384F'};
 region.format.wrapText=true;region.format.verticalAlignment='center';
 region.format.rowHeight=55;
 for(let j=0;j<n;j++){
  const col=sh.getRangeByIndexes(0,j,values.length,1);
  col.format.columnWidth=tab.widths[j];
  if(data.some(row=>/^Открыть (сайт|снимок)$/.test(row[j]))){
   sh.getRangeByIndexes(1,j,data.length,1).format.font={name:'Helvetica Neue',size:10,color:'#0863A1',underline:'single'};
  }
 }
 if(tab.name==='Все маркетинговые находки'||tab.name==='Все идеи'){
 const inputs=sh.getRangeByIndexes(1,n-2,data.length,2);
 inputs.format.fill='#FFF3D5';
 sh.getRangeByIndexes(1,n-1,data.length,1).dataValidation={rule:{type:'list',values:['Использовать','Возможно использовать','Избранное','Не подходит','Изучить подробнее']}};
 }
 if(tab.name==='Сводная статистика'){
 for(const c of ['D','H'])sh.getRange(c+'2:'+c+values.length).setNumberFormat('0.0%');
 }
 const head=sh.getRangeByIndexes(0,0,1,n);
 head.format.fill='#233B50';head.format.font={name:'Helvetica Neue',size:10,bold:true,color:'#FFFFFF'};
 head.format.horizontalAlignment='center';head.format.rowHeight=43;
 const max=Math.min(values.length,5);
 for(let i=1;i<max;i++){
   let lines=Math.max(...values[i].map((s,j)=>Math.ceil(String(s).length/(tab.widths[j]*0.83))));
   sh.getRangeByIndexes(i,0,1,n).format.rowHeight=Math.max(36,lines*16+12);
 }
 const blob=await wb.render({sheetName:tab.name,range:'A1:'+letters[Math.min(n-1,4)]+max,format:'png',scale:0.72});
 await fs.writeFile('work/previews/'+process.argv[2]+'-'+String(idx+1).padStart(2,'0')+'.png',new Uint8Array(await blob.arrayBuffer()));
 console.log(idx+1,tab.name,values.length);
}
wb.recalculate();
const check=await wb.inspect({kind:'table',range:"'"+tabs[0].name+"'!A1:C3",include:'values',tableMaxRows:3,tableMaxCols:3,maxChars:220});
console.log(check.ndjson.slice(0,220));
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:5},maxChars:220});
console.log(errors.ndjson.slice(0,220));
await fs.writeFile('work/'+process.argv[2]+'-links.json',JSON.stringify(links));
const exported=await SpreadsheetFile.exportXlsx(wb);
await exported.save('work/'+process.argv[2]+'.xlsx');
