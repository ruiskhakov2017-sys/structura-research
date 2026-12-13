const {chromium}=require('playwright'),fs=require('fs');
const out='Stage_Marketing_Research/19_Проверка_очереди/', path='work/lateone/';
fs.mkdirSync(path,{recursive:true});
const sleep=t=>new Promise(r=>setTimeout(r,t));process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY='1';
const ids=['W2-01-15','W2-11-10','W2-02-13','W2-02-08','W2-21-10','W2-07-08','W2-17-08'];
(async()=>{let b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
async function worker(){while(ids.length){
const id=ids.shift(),url=JSON.parse(fs.readFileSync('work/render/'+id+'.json')).url,ctx=await b.newContext({viewport:{width:1440,height:900},acceptDownloads:false,serviceWorkers:'block'}),p=await ctx.newPage();let data={id,url,shots:[]};
try{
await ctx.route('**/*',r=>!['GET','HEAD','OPTIONS'].includes(r.request().method())||r.request().resourceType()==='media'?r.abort().catch(()=>{}):r.continue().catch(()=>{}));
let resp=await p.goto(url,{waitUntil:'commit',timeout:22000});if(resp.status()>=400)throw Error('HTTP '+resp.status());
await p.waitForLoadState('domcontentloaded',{timeout:14000}).catch(()=>{});await sleep(5500);
if(/access denied|robot check|captcha|just a moment|forbidden/i.test(await p.title()))throw Error('access');
data.text=(await p.locator('body').innerText({timeout:5000})).slice(0,32000);
let height=await p.evaluate(()=>document.body.scrollHeight);
async function shot(name){let file='S-'+id+'-'+name+'.jpg';const s=await p.screenshot({type:'jpeg',quality:81,timeout:6000});fs.writeFileSync(out+file,s);data.shots.push({file,pos:await p.evaluate(()=>Math.round(scrollY))})}
for(let j=0;j<=Math.min(23,Math.ceil((height-900)/752));j++){await p.evaluate(y=>window.scrollTo({top:y,behavior:'instant'}),j*752);await sleep(640);await shot(j)}
if(id==='W2-02-08'){
 let el=p.getByRole('button',{name:/Нужны ли технические/i}).first();if(await el.count()){await el.scrollIntoViewIfNeeded({timeout:3000});await el.click({timeout:3500});await sleep(600);await shot('faq');data.after=(await p.locator('body').innerText()).slice(-1800)}
}
if(id==='W2-11-10'){
 let el=p.getByRole('button',{name:/^Services/}).first();if(await el.count()){await el.click({timeout:3000});await sleep(500);await shot('nav');data.after=(await p.locator('body').innerText()).slice(0,1200)}
}
}catch(e){data.error=e.message.slice(0,130)}finally{await ctx.close();fs.writeFileSync(path+id+'.json',JSON.stringify(data));console.log(id,data.shots.length,data.error||'')}
}}
try{await Promise.all([worker(),worker(),worker(),worker()])}finally{await b.close()}})()