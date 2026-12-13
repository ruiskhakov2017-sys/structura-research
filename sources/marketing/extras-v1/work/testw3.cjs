const {chromium}=require('playwright'),fs=require('fs');
const urls={"W1-24-00": "https://elasticbrains.de/", "W2-04-26-bfe83d71e": "https://revopshq.com/roi-calculator", "W2-06-10-c3482a3c3": "https://mihronai.ca/blog-missed-calls-cost-canada.html", "W2-07-08-00": "https://aiautomationagency.com.au/", "W2-07-11-4492359a2": "https://yesai.au/ai-roi-calculator/", "W2-09-01-72ca8bf42": "https://alpeniq.ch/de/preise", "W2-09-09-860d1bb36": "https://evoya.ai/en/pricing/roi-calculator/", "W2-10-01-f55dbfcd5": "https://modernagents.ai/savings-calculator", "W2-11-01-732c44495": "https://n8nsolutions.nl/tools/roi-calculator/", "W2-19-09-e93fb8f75": "https://pugliai.com/roi-calculator.html", "W2-20-07-0a4c18f71": "https://easyautomate.pl/kalkulator-oszczednosci-z-automatyzacja", "W2-22-02-17626d3c5": "https://www.boardroom-ai.ae/tools/lost-revenue-calculator"}; const ids=Object.keys(urls);
const dir='work/probes3/';fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 async function grab(id){
 const input={url:urls[id]};
 const ctx=await b.newContext({viewport:{width:1440,height:930},acceptDownloads:false,serviceWorkers:'block'});
 let data={id,url:input.url};
 try{
 const p=await ctx.newPage();p.setDefaultTimeout(7500);
 await ctx.route('**/*',r=>(['GET','HEAD','OPTIONS'].includes(r.request().method())&&r.request().resourceType()!=='media'?r.continue():r.abort()).catch(()=>{}));
 await p.goto(input.url,{waitUntil:'commit',timeout:20000});
 await p.waitForTimeout(4000);
 let slider=p.locator('input[type=range]:visible').last(); if(!await slider.count()){slider=p.locator('input[type=number]:visible').last();data.number=true}
 if(!await slider.count())return;
 await slider.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(850);
 const value=()=>slider.evaluate(e=>[e.value,e.min,e.max,e.step,e.name,e.getAttribute('aria-label')]);
 const lines=()=>p.evaluate(()=>document.body.innerText.split('\n').filter(t=>t.match(/\d/)&&t.length<140).map(t=>t.trim()));
 const old=await lines();data.before=await value();
 await slider.press(data.before[0]===data.before[2]?'ArrowDown':'ArrowUp');await p.waitForTimeout(1600);
 data.after=await value();const now=await lines();
 data.was=old.filter(t=>!now.includes(t)).slice(0,20);data.became=now.filter(t=>!old.includes(t)).slice(0,20);
 if(data.after[0]!==data.before[0]){
 data.changed=true;}
 }catch(e){data.error=e.message.slice(0,125)}
 finally{fs.writeFileSync(dir+id+'.json',JSON.stringify(data));await ctx.close()}
 }
 async function worker(){while(ids.length)await grab(ids.shift())}
 await Promise.all([worker(),worker(),worker()]);await b.close()
})()
