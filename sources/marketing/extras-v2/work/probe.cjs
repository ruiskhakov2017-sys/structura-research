const {chromium}=require('playwright'),fs=require('fs');
const ids=['W2-04-03','W2-05-07','W2-11-05','W1-21','W2-07-08','W2-14-09','W2-15-02','W2-19-02','W2-01-02','W2-10-03','W2-09-03','W2-01-20','W2-04-29','W2-15-05'];
const dir='work/probes/';fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 async function grab(id){
 const input=JSON.parse(fs.readFileSync('work/render/'+id+'.json'));
 const ctx=await b.newContext({viewport:{width:1440,height:930},acceptDownloads:false,serviceWorkers:'block'});
 let data={id,url:input.url};
 try{
 const p=await ctx.newPage();p.setDefaultTimeout(7500);
 await ctx.route('**/*',r=>(['GET','HEAD','OPTIONS'].includes(r.request().method())&&r.request().resourceType()!=='media'?r.continue():r.abort()).catch(()=>{}));
 await p.goto(input.url,{waitUntil:'domcontentloaded',timeout:18000});
 await p.waitForTimeout(1500);
 const slider=p.locator('input[type=range]:visible').first();
 if(!await slider.count())return;
 await slider.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(850);
 const value=()=>slider.evaluate(e=>[e.value,e.min,e.max,e.step,e.name,e.getAttribute('aria-label')]);
 const lines=()=>p.evaluate(()=>document.body.innerText.split('\n').filter(t=>t.match(/\d/)&&t.length<140).map(t=>t.trim()));
 const old=await lines();data.before=await value();
 await slider.press(data.before[0]===data.before[2]?'ArrowLeft':'ArrowRight');await p.waitForTimeout(900);
 data.after=await value();const now=await lines();
 data.was=old.filter(t=>!now.includes(t)).slice(0,20);data.became=now.filter(t=>!old.includes(t)).slice(0,20);
 if(data.after[0]!==data.before[0]){
 data.file=id+'-probe.jpg';await p.screenshot({path:'Stage_Marketing_Research/13_Screenshots/'+data.file,quality:84,timeout:8500});}
 }catch(e){data.error=e.message.slice(0,125)}
 finally{fs.writeFileSync(dir+id+'.json',JSON.stringify(data));await ctx.close()}
 }
 async function worker(){while(ids.length)await grab(ids.shift())}
 await Promise.all([worker(),worker(),worker()]);await b.close()
})()
