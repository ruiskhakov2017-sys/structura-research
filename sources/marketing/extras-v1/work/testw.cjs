const {chromium}=require('playwright'),fs=require('fs');
const urls={"W1-21-08a8f6716": "https://www.ovidius.ai/resources", "W2-01-10-1d9a45a74": "https://avat.studio/tools/kalkulyator-avtomatizacii/", "W2-06-02-1e8bc380b": "https://theautomators.ai/tools/customer-service-calculator/", "W2-06-04-b1ad59a09": "https://thepenguin.group/roi-calculator/", "W2-07-11-4492359a2": "https://yesai.au/ai-roi-calculator/", "W2-07-19-d2a67b336": "https://quantana.com.au/ai-cost-calculator", "W2-09-09-860d1bb36": "https://evoya.ai/en/pricing/roi-calculator/", "W2-12-07-299a5628c": "https://hugarro.be/ai-calculator", "W2-15-04-67f4fb215": "https://ai-ag.dk/besparelses-kalkulator", "W2-19-09-e93fb8f75": "https://pugliai.com/roi-calculator.html", "W2-20-07-0a4c18f71": "https://easyautomate.pl/kalkulator-oszczednosci-z-automatyzacja", "W2-22-01-899d186af": "https://shichifukutekx.ai/en/tools/ai-roi-calculator", "W1-07-2ee632236": "https://www.lumay.ai/resources/ai-workflow-roi-calculator", "W1-23-6567a3238": "https://flowlyn.com/tools/zai-api-pricing-calculator", "W2-04-13-93a55c500": "https://esipick.tech/resources/roi-calculator", "W2-04-16-74634b29d": "https://www.swiftbiz.ai/tools/ai-automation-roi-calculator", "W2-05-06-037da5ada": "https://ampliflow.ai/tools/missed-call-calculator", "W2-10-01-f55dbfcd5": "https://modernagents.ai/savings-calculator", "W2-15-05-576657678": "https://www.noworkr.com/roi-calculator", "W2-16-06-77139f732": "https://attentio.no/roi-kalkulator#ind=craft&goal=lead&mode=pct&tmode=pct&src=est&aov=25000&gm=40&cogs=15000&labor=0&rep=1&churn=3&budget=30000&cpl=800&q=60&cr=40&tpct=20&tkr=3000&agency=0&prod=0&other=0&sales=0&cap=0&scCc=20&scCr=-20&scOc=-15&scOr=15", "W2-11-02-a8d8f5566": "https://www.nina-ai.nl/en/ai-savings-calculator", "W1-09-d271f0c50": "https://superdupr.com/missed-call-calculator", "W1-11-02e3ec7ca": "https://autoesta.com/automation-roi-calculator/", "W2-04-26-bfe83d71e": "https://revopshq.com/roi-calculator", "W2-05-09-7e2ff0487": "https://theaiconsultancy.ai/tools/claude-cost-calculator", "W2-06-10-c3482a3c3": "https://mihronai.ca/blog-missed-calls-cost-canada.html", "W2-07-03-15388d132": "https://osher.com.au/free-tools/automation-roi-calculator/", "W2-11-03-b9d6c1cb2": "https://nextriq.nl/roi-calculator", "W2-11-18-f9a4b7150": "https://www.closedin.io/tools/roi-calculator", "W2-13-04-eb90e7f09": "https://waimia.com/ressources/outils/calculateur-roi-ia", "W2-14-09-00": "https://walma.ai/", "W2-16-10-4714cfa57": "https://www.aisolutions.no/roi-calculator", "W2-22-02-17626d3c5": "https://www.boardroom-ai.ae/tools/lost-revenue-calculator", "W2-04-03-00": "https://www.forgentsystems.com/", "W2-19-02-00": "https://liquidagency.eu/", "W2-09-01-72ca8bf42": "https://alpeniq.ch/de/preise", "W2-22-12-5bf459896": "https://birbalai.com/tools/mvno-launch-checklist", "W1-05-55e030bca": "https://markovate.com/openai-llm-api-pricing-calculator/", "W1-08-83d82e20a": "https://cloudmotiv.ai/ai-automation-agency-pricing-usa", "W2-06-13-6c9f3f1ef": "https://compassaigroup.com/tools/ai-receptionist-roi", "W2-15-02-b60b9c982": "https://www.implement-ai.dk/automatisering/", "W2-21-05-03f0ba8d2": "https://duck-agency.com/operations", "W2-08-06-00": "https://www.tk-agency.dev/", "W2-04-20-301ae2e12": "https://rtslabs.com/ai-pilot-rescue", "W2-11-01-732c44495": "https://n8nsolutions.nl/tools/roi-calculator/", "W1-24-00": "https://elasticbrains.de/", "W2-06-02-474c227f4": "https://theautomators.ai/tools/roi-calculator/", "W2-07-08-00": "https://aiautomationagency.com.au/", "W2-02-01-22f4bc8d4": "https://aisol.kz/tools/roi-calculator-widget.html", "W2-11-05-00": "https://www.sevenai.nl/", "W1-21-00": "https://www.ovidius.ai/"}; const ids=Object.keys(urls);
const dir='work/probes2/';fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 async function grab(id){
 const input={url:urls[id]};
 const ctx=await b.newContext({viewport:{width:1440,height:930},acceptDownloads:false,serviceWorkers:'block'});
 let data={id,url:input.url};
 try{
 const p=await ctx.newPage();p.setDefaultTimeout(7500);
 await ctx.route('**/*',r=>(['GET','HEAD','OPTIONS'].includes(r.request().method())&&r.request().resourceType()!=='media'?r.continue():r.abort()).catch(()=>{}));
 await p.goto(input.url,{waitUntil:'domcontentloaded',timeout:18000});
 await p.waitForTimeout(1500);
 let slider=p.locator('input[type=range]:visible').first(); if(!await slider.count()){slider=p.locator('input[type=number]:visible').first();data.number=true}
 if(!await slider.count())return;
 await slider.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(850);
 const value=()=>slider.evaluate(e=>[e.value,e.min,e.max,e.step,e.name,e.getAttribute('aria-label')]);
 const lines=()=>p.evaluate(()=>document.body.innerText.split('\n').filter(t=>t.match(/\d/)&&t.length<140).map(t=>t.trim()));
 const old=await lines();data.before=await value();
 await slider.press(data.before[0]===data.before[2]?'ArrowDown':'ArrowUp');await p.waitForTimeout(900);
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
