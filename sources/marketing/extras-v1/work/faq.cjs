const {chromium}=require('playwright'),fs=require('fs');const dir='work/faq/';fs.mkdirSync(dir,{recursive:true});
const rows=JSON.parse(fs.readFileSync('work/pack.json')).marketing_findings.filter(f=>'CIS26 CIS28 CIS12 CIS16 CIS11 WORLD37'.split(' ').includes(f.id))
;(async()=>{const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true})
for(const url of new Set(rows.map(f=>f.url))){
 const ctx=await b.newContext({viewport:{width:1440,height:950},serviceWorkers:'block',acceptDownloads:false})
 try{const p=await ctx.newPage();p.setDefaultTimeout(4500);await ctx.route('**/*',r=>(['GET','HEAD','OPTIONS'].includes(r.request().method())&&r.request().resourceType()!=='media'?r.continue():r.abort()).catch(()=>{}))
 const res=await p.goto(url,{waitUntil:'commit',timeout:12000});if(!res.ok())continue;await p.waitForTimeout(2800)
 for(const x of rows.filter(f=>f.url===url)){
 try{const q=p.getByText(x.quote,{exact:false}).first();if(!await q.count())continue;const status=await q.evaluate(el=>{el.scrollIntoView({block:'center',behavior:'instant'});let a=el.closest('details,button,[role=button],a');return {form:!!el.closest('form,a'),tag:a?.tagName,opened:a?.hasAttribute('open')||a?.getAttribute('aria-expanded')==='true'}});if(status.form)continue
 if(!status.opened){await p.waitForTimeout(350);await q.click()}
 await p.waitForTimeout(750);await q.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(350)
 let y=await p.evaluate(()=>scrollY);console.log(x.id,y);await p.screenshot({path:dir+x.filename,quality:87});fs.writeFileSync(dir+x.id+'.json',JSON.stringify({id:x.id,y,url,text:await p.locator('body').innerText()}))}catch(e){console.log(e.message.slice(0,55))}}
 }catch(e){console.log(e.message.slice(0,55))}finally{await ctx.close()}}
await b.close()})()
