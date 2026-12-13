const {chromium}=require('playwright'),fs=require('fs');
const out='Stage_Marketing_Research/13_Screenshots/', path='work/target/';
fs.mkdirSync(path,{recursive:true});
const pause=t=>new Promise(r=>setTimeout(r,t));
const readings=new Map();
for(const group of ['cis','world']){
 const content=fs.readFileSync('Stage_Marketing_Research/14_Database/expert_'+group+'.jsonl','utf8').trim().replace(/^\uFEFF/,'').split(/\r?\n/);
 content.forEach((l,i)=>{if(!l.trim())return;const x=JSON.parse(l);const url=x.url.split('#')[0];if(!readings.has(url))readings.set(url,[]);readings.get(url).push({key:group+(i+1),quote:x.quote,title:x.title});});
}
const queue=JSON.parse(fs.readFileSync('work/capture.json'));
async function run(b,[url,items]){
 const dest=path+items[0].key+'.json';let d={url,items,shots:[]};
 if(fs.existsSync(dest))return;
 const ctx=await b.newContext({viewport:{width:1440,height:950},serviceWorkers:'block',acceptDownloads:false});
 const deadline=setTimeout(()=>ctx.close().catch(()=>{}),45000);
 try{
 const p=await ctx.newPage();p.setDefaultTimeout(7500);
 await ctx.route('**/*',r=>(['GET','HEAD','OPTIONS'].includes(r.request().method())&&r.request().resourceType()!=='media'?r.continue():r.abort()).catch(()=>{}));
 const res=await p.goto(url,{waitUntil:'commit',timeout:17000});
 if(res.status()>=400)throw Error('HTTP '+res.status());
 await p.waitForLoadState('domcontentloaded',{timeout:6700}).catch(()=>{});
 await pause(1400);d.text=(await p.locator('body').innerText()).slice(0,95000);d.title=await p.title();d.final=p.url();
 for(const x of items){
 const match=await p.evaluate(q=>{
 const clean=s=>(s||'').normalize('NFKC').toLowerCase().replace(/ё/g,'е').replace(/[^\p{L}\d]+/gu,'');
 const key=clean(q);if(!key)return;
 let els=[...document.querySelectorAll('body *:not(script,style,svg,path,meta)')].filter(e=>e.textContent.length<2300&&clean(e.textContent).includes(key)&&e.getBoundingClientRect().height>0&&e.getBoundingClientRect().width>0&&getComputedStyle(e).visibility!=='hidden');
 els.sort((a,b)=>a.textContent.length-b.textContent.length);
 if(!els.length)return;
 let el=els[0];let y=el.getBoundingClientRect().top+scrollY;
 let panel=el.closest('section, article, form');if(panel&&panel.getBoundingClientRect().top+scrollY>y-520)y=panel.getBoundingClientRect().top+scrollY+100;
 window.scrollTo({top:Math.max(0,y-240),behavior:'instant'});return {y:Math.round(y),tag:el.tagName};
 },x.quote);
 if(!match)continue;
 await pause(800);
 const pos=Math.round(await p.evaluate(()=>scrollY));
 const file='EX-'+x.key+'.jpg';
 const buffer=await p.screenshot({type:'jpeg',quality:86,timeout:8500});
 fs.writeFileSync(out+file,buffer);
 d.shots.push({file,pos,...match,t:x.title,lines:x.quote,key:x.key});
 }
 }catch(e){d.error=e.message.slice(0,160)}
 finally{clearTimeout(deadline);await ctx.close().catch(()=>{});fs.writeFileSync(dest,JSON.stringify(d))}
}
(async()=>{const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
async function worker(){while(queue.length)await run(b,queue.shift())}
await Promise.all([worker(),worker(),worker(),worker()]);await b.close()})()
