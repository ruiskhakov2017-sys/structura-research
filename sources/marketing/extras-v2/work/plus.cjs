const {chromium}=require('playwright'),fs=require('fs');
const out='Stage_Marketing_Research/13_Screenshots/', path='work/target/';
fs.mkdirSync(path,{recursive:true});
const pause=t=>new Promise(r=>setTimeout(r,t));
const readings=new Map();
for(const group of ['cis','world']){
 const content=fs.readFileSync('Stage_Marketing_Research/14_Database/expert_'+group+'.jsonl','utf8').trim().replace(/^\uFEFF/,'').split(/\r?\n/);
 content.forEach((l,i)=>{if(!l.trim())return;const x=JSON.parse(l);const url=x.url.split('#')[0];if(!readings.has(url))readings.set(url,[]);readings.get(url).push({key:group+(i+1),quote:x.quote,title:x.title});});
}
const queue=[["https://www.fruitionservices.io/ai-use-cases", [{"key": "plus1", "quote": "Search 279 use cases", "title": "\u041e\u0442\u0434\u0435\u043b\u044c\u043d\u044b\u0439 \u0441\u0447\u0451\u0442\u0447\u0438\u043a \u0440\u0435\u0448\u0435\u043d\u0438\u0439 \u0441 \u0418\u0418"}]], ["https://www.kt-team.ru/solutions/ai-for-business/agent-catalog", [{"key": "plus2", "quote": "\u041f\u043e\u0434\u0433\u043e\u0442\u043e\u0432\u0438\u0442\u044c \u0431\u0430\u043d\u043a\u043e\u0432\u0441\u043a\u0443\u044e \u0432\u044b\u043f\u0438\u0441\u043a\u0443 \u043a \u0440\u0430\u0437\u043d\u0435\u0441\u0435\u043d\u0438\u044e \u0432 1\u0421", "title": "\u041a\u043e\u043d\u0435\u0447\u043d\u0430\u044f \u0442\u043e\u0447\u043a\u0430 \u0432 \u043f\u0440\u0438\u0432\u044b\u0447\u043d\u043e\u0439 \u0441\u0438\u0441\u0442\u0435\u043c\u0435"}]], ["https://www.forgentsystems.com/n8n-workflows", [{"key": "plus3", "quote": "65 ready-to-use automations", "title": "\u0428\u0430\u0431\u043b\u043e\u043d \u043f\u0440\u043e\u0446\u0435\u0441\u0441\u0430 \u0434\u043b\u044f \u0441\u0430\u043c\u043e\u0441\u0442\u043e\u044f\u0442\u0435\u043b\u044c\u043d\u043e\u0433\u043e \u0437\u0430\u043f\u0443\u0441\u043a\u0430"}]], ["https://esipick.tech/agents", [{"key": "plus4", "quote": "Can I book you a viewing", "title": "\u041c\u0438\u043d\u0438-\u0434\u0438\u0430\u043b\u043e\u0433 \u0432\u043c\u0435\u0441\u0442\u043e \u043e\u0431\u0449\u0435\u0439 \u0445\u0430\u0440\u0430\u043a\u0442\u0435\u0440\u0438\u0441\u0442\u0438\u043a\u0438"}]], ["https://ampliflow.ai/services/automation", [{"key": "plus5", "quote": "See the steps, the checks and what is worth measuring", "title": "\u0422\u0440\u0438 \u0432\u043e\u043f\u0440\u043e\u0441\u0430 \u043a \u043a\u0430\u0436\u0434\u043e\u0439 \u0430\u0432\u0442\u043e\u043c\u0430\u0442\u0438\u0437\u0430\u0446\u0438\u0438"}]], ["https://www.ailabaustralia.com/n8n-templates", [{"key": "plus6", "quote": "Are credentials or API keys included", "title": "\u0421\u043f\u0438\u0441\u043e\u043a \u0442\u0440\u0435\u0431\u043e\u0432\u0430\u043d\u0438\u0439 \u0434\u043e \u0441\u043a\u0430\u0447\u0438\u0432\u0430\u043d\u0438\u044f \u0448\u0430\u0431\u043b\u043e\u043d\u0430"}]], ["https://www.automatisierung.at/anwendungsfaelle", [{"key": "plus7", "quote": "Was m\u00f6chten Sie nicht mehr manuell machen", "title": "\u0412\u044b\u0431\u043e\u0440 \u043e\u0442 \u043e\u0431\u0440\u0430\u0442\u043d\u043e\u0433\u043e"}]], ["https://shichifukutekx.ai/en/agents", [{"key": "plus8", "quote": "Non-conformance draft from shop-floor notes", "title": "\u041e\u043f\u0435\u0440\u0430\u0446\u0438\u044f \u0432 \u043f\u0430\u0440\u0435 \u0441 \u0434\u043e\u043b\u0436\u043d\u043e\u0441\u0442\u044c\u044e"}]], ["https://flow.digital/use-cases", [{"key": "plus9", "quote": "Abandoned cart recovery", "title": "\u041f\u043e\u0438\u0441\u043a \u043f\u043e \u0432\u044b\u043f\u043e\u043b\u043d\u044f\u0435\u043c\u043e\u0439 \u0440\u0430\u0431\u043e\u0442\u0435 \u0438 \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u0430\u043c"}]], ["https://rtslabs.com/agentic-ai", [{"key": "plus10", "quote": "ROSTER LIVE", "title": "\u0413\u043e\u0442\u043e\u0432\u043d\u043e\u0441\u0442\u044c \u0431\u0438\u0431\u043b\u0438\u043e\u0442\u0435\u043a\u0438 \u043f\u043e \u043e\u0442\u0440\u0430\u0441\u043b\u044f\u043c"}]], ["https://provem.ai/leistungen/", [{"key": "plus11", "quote": "Was soll ich dir abnehmen", "title": "\u041f\u043e\u043c\u043e\u0449\u043d\u0438\u043a \u0441\u043f\u0440\u0430\u0448\u0438\u0432\u0430\u0435\u0442, \u0447\u0442\u043e \u0432\u0437\u044f\u0442\u044c \u043d\u0430 \u0441\u0435\u0431\u044f"}]], ["https://www.metacto.com/tools/ai-readiness-assessment", [{"key": "plus12", "quote": "One piece of work, not a department", "title": "\u041e\u0434\u043d\u043e \u0434\u0435\u043b\u043e \u043d\u0430 \u0432\u043d\u0443\u0442\u0440\u0435\u043d\u043d\u0435\u043c \u044f\u0437\u044b\u043a\u0435 \u043a\u043e\u043c\u043f\u0430\u043d\u0438\u0438"}]], ["https://dotbite.at/ai-readiness-check", [{"key": "plus13", "quote": "Skipping is always allowed", "title": "\u041f\u0440\u0430\u0432\u043e \u043f\u0440\u043e\u043f\u0443\u0441\u0442\u0438\u0442\u044c \u0432\u043e\u043f\u0440\u043e\u0441 \u0441 \u043d\u0435\u0438\u0437\u0432\u0435\u0441\u0442\u043d\u044b\u043c\u0438 \u0446\u0438\u0444\u0440\u0430\u043c\u0438"}]], ["https://shichifukutekx.ai/en/tools/ai-readiness-check", [{"key": "plus14", "quote": "Where do the documents your teams work from live", "title": "\u041a\u0430\u0440\u0442\u0430 \u043c\u0435\u0441\u0442 \u0445\u0440\u0430\u043d\u0435\u043d\u0438\u044f \u0434\u043e\u043a\u0443\u043c\u0435\u043d\u0442\u043e\u0432 \u043f\u0435\u0440\u0432\u044b\u043c \u0432\u043e\u043f\u0440\u043e\u0441\u043e\u043c"}]], ["https://zagnex.com/de/ki-automatisierung", [{"key": "plus15", "quote": "Stellen Sie den Kostenbetrag ein", "title": "\u041f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c \u043f\u043e\u0440\u043e\u0433 \u0441\u043e\u0433\u043b\u0430\u0441\u043e\u0432\u0430\u043d\u0438\u044f \u0440\u0430\u0441\u0445\u043e\u0434\u0430"}]], ["https://esipick.tech/replify-demo.html", [{"key": "plus16", "quote": "step in when a customer is upset", "title": "\u0414\u0430\u0442\u044c \u043a\u043b\u0438\u0435\u043d\u0442\u0443 \u0441\u0430\u043c\u043e\u043c\u0443 \u043f\u0435\u0440\u0435\u0445\u0432\u0430\u0442\u0438\u0442\u044c \u0440\u0430\u0437\u0433\u043e\u0432\u043e\u0440"}]], ["https://www.nina-ai.nl/ai-agents", [{"key": "plus17", "quote": "Aanpassen, inperken, afkeuren", "title": "\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435 \u043f\u043b\u0430\u043d\u0430 \u0434\u043e \u0438\u0441\u043f\u043e\u043b\u043d\u0435\u043d\u0438\u044f"}]], ["https://neddev.com/nl/ai-agents/", [{"key": "plus18", "quote": "Vier AI-agents met elk een eigen bureau", "title": "\u0420\u0430\u0441\u043f\u0440\u0435\u0434\u0435\u043b\u0435\u043d\u0438\u0435 \u0437\u0430\u0434\u0430\u0447 \u043f\u043e \u0432\u0438\u0440\u0442\u0443\u0430\u043b\u044c\u043d\u044b\u043c \u0441\u0442\u043e\u043b\u0430\u043c"}]]];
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
await Promise.all([worker(),worker(),worker()]);await b.close()})()
