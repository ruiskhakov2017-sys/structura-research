process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY='1';
const {chromium}=require('playwright'), fs=require('fs');
const out='Stage_Marketing_Research/19_Проверка_очереди/', path='work/late/';
fs.mkdirSync(path,{recursive:true});
const all=require('./audit.json').flatMap(a=>a.urls.map((url,i)=>({aid:a.aid,id:a.aid+(i?'b':''),url})));
const sleep=t=>new Promise(r=>setTimeout(r,t));
const queue=process.argv[2]?JSON.parse(fs.readFileSync(process.argv[2])):all;
if(false)queue.sort((a,b)=>a.kind.localeCompare(b.kind));
async function get(page){
 return await page.evaluate(()=>{
 const tidy=t=>(t||'').replace(/\s+/g,' ').trim();
 const rect=e=>e.getBoundingClientRect();
 const visible=e=>rect(e).width>5&&rect(e).height>4&&getComputedStyle(e).visibility!=='hidden';
 const items=q=>Array.from(document.querySelectorAll(q)).filter(visible);
 const headings=items('h1,h2,h3,h4,[role=heading],.t-title,.t-heading,.t-section__title').map(e=>({t:tidy(e.innerText).slice(0,200),y:Math.round(rect(e).top+scrollY),tag:e.tagName})).filter(x=>x.t);
 const links=items('a[href],button,[role=button],input[type=submit]').map(e=>[tidy(e.innerText||e.value||e.getAttribute('aria-label')).slice(0,100),e.href||'',Math.round(rect(e).top+scrollY)]).filter(a=>a[0]).slice(0,350);
 const forms=items('form').map(e=>[Math.round(rect(e).top+scrollY),Array.from(e.querySelectorAll('input:not([type=hidden]),textarea,select')).filter(visible).map(x=>[x.type,x.placeholder||x.name||''])]);
 const widgets=items('input[type=range], input[type=number], [role=slider], input[type=radio],select,details,video,iframe').map(e=>[e.type||e.tagName,Math.round(rect(e).top+scrollY),e.title||e.name||'']).slice(0,100);
 const hero=items('h1,h2,p,li,button,a,.tn-atom,.t-title,.t-descr').filter(e=>rect(e).top<850&&rect(e).bottom>0&&rect(e).left<innerWidth&&rect(e).right>0).map(e=>tidy(e.innerText)).filter(t=>t&&t.length<600).slice(0,60);
 const media=items('img,svg,video,canvas,iframe').filter(e=>rect(e).width>75&&rect(e).top<850&&rect(e).bottom>0).map(e=>[e.tagName,e.alt||e.title||'',Math.round(rect(e).width),Math.round(rect(e).height)]).slice(0,16);
 return {url:location.href,title:document.title,headings,links,forms,widgets,hero,media,height:document.documentElement.scrollHeight,text:(document.body?.innerText||'').slice(0,70000)};
 });
}
const priorities=[/калькул|рассчит|посчитать|calculator|calculat|rechner|kalkul|simulat|diagnos|quiz|calculer|bereken|berechn|test.*ai|квиз|вопросов|check[- ]?up|assess|evalua|kost.*(zeit|hand)|kostenrechner/i,/теря|теряет|бол[ьи]|знаком|устали|надоело|проблем|почему|before.{0,8}after|до и после|wast|losing|still |pain|struggl|frustr|manuell|repetitiv|tired|bottleneck|sounds? familiar|zeitverlust|rutin|time.?consum|handmatig/i,/стоим|тариф|гарант|цен[ыа]|платите|сколько|pricing|tarif|garant|preis|pakkett|paket|kostet|investment|guarantee|risk.free|per month|refund|záruk|prezzi|cennik|prijs|pil[oт]|protot|прототип/i,/демо|сценари|каталог|попроб|выбер|отрасли|use.?case|in action|explore|solution library|workflow library|demo|industries|branchen|løsninger|sectoren|toepassingen|cas d.us|try it|artikel/i,/цифр|эконом|результат|истори|реальн|успех|возврат|roi|saved|savings|success|results|hours|кейсы|clients say|stimmen|отзыв|реализован|founder|основател/i,/частые|вопрос|процесс|этап|обсуди|как мы|how we|faq|how it works|our process|working with|contact|vragen|fragen|внедрени|talk to/i];
async function processOne(browser,x){
 const dest=path+x.id+'.json';
 if(fs.existsSync(dest)&&!x.force)return;
 let d={...x,shots:[]},ctx,deadline;
 try{
 ctx=await browser.newContext({viewport:{width:1440,height:900},acceptDownloads:false,serviceWorkers:'block'});
 deadline=setTimeout(()=>ctx.close().catch(()=>{}),x.deep?42000:32000);
 const page=await ctx.newPage();page.setDefaultTimeout(5200);
 await ctx.route('**/*',r=>{
 const req=r.request();
 if(!['GET','HEAD','OPTIONS'].includes(req.method())||req.resourceType()==='media'||/google-analytics\.com|mc\.yandex\.|facebook\.net|hotjar\.com|doubleclick\.net|clarity\.ms|googletagmanager\.com/.test(req.url()))return r.abort().catch(()=>{});
 return r.continue().catch(()=>{});
 });
 let response=await page.goto(x.url,{waitUntil:'commit',timeout:28000});
 d.status=response?.status();if(d.status>=400)throw Error('HTTP '+d.status);
 await page.waitForLoadState('domcontentloaded',{timeout:6100}).catch(()=>{});
 await page.waitForSelector('body',{timeout:3500});
 await sleep(x.force?3300:1150);
 let data=await get(page);
 if(data.text.trim().length<180){await sleep(1800);data=await get(page)}
 Object.assign(d,data);
 if(/just a moment|access denied|robot check|forbidden|attention required|checking your browser|captcha|проверка браузера|security verification/i.test(data.title)||data.text.trim().length<55)throw Error('Контент недоступен или проверка браузера');
 async function shoot(label,y,t){
 if(y!==null){await page.evaluate(y=>window.scrollTo({top:y,behavior:'instant'}),y);await sleep(550)}
 const pos=await page.evaluate(()=>Math.round(scrollY));
 const file=x.id+'-'+label+'.jpg';
 const buffer=await page.screenshot({type:'jpeg',quality:81,timeout:4600});
 fs.writeFileSync(out+file,buffer);
 const lines=await page.evaluate(()=>[...document.querySelectorAll('h1,h2,h3,h4,p,li,a,button,.tn-atom,.t-title,.t-descr,label,summary')].filter(e=>{let b=e.getBoundingClientRect();return b.height>0&&b.top<innerHeight&&b.bottom>0&&b.left<innerWidth&&b.right>0&&getComputedStyle(e).visibility!=='hidden'}).map(e=>e.innerText?.trim()).filter(t=>t&&t.length<600).join('\n').slice(0,6000)).catch(()=>'');
 d.shots.push({file,pos,t,lines});
 }
 await shoot('hero',null,data.headings[0]?.t||data.title);
 const chosen=[0];
 for(const [kind,re] of priorities.entries()){
 let candidates=[...data.headings.filter(h=>re.test(h.t))];
 if(kind===0)candidates.unshift(...data.widgets.filter(a=>['number','range','slider'].includes(a[0])).map(a=>({y:a[1]-160,t:a[0]})));
 for(const h of candidates){
 const y=Math.max(0,Math.min(h.y-125,data.height-900));
 if(chosen.every(v=>Math.abs(v-y)>620)){
 await shoot('b'+kind,y,h.t);chosen.push(y);break;
 }
 }
 if(chosen.length>=(x.deep?2:5))break;
 }
 if(!x.deep){
 await page.setViewportSize({width:390,height:844});await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));await sleep(550);
 d.mobile=(await get(page)).hero;await shoot('mobile',null,'390 × 844');
 }
 }catch(e){d.error=e.message.slice(0,230)}
 finally{clearTimeout(deadline);if(ctx)await ctx.close().catch(()=>{});if(d.shots.length||!fs.existsSync(dest))fs.writeFileSync(dest,JSON.stringify(d));}
}
(async()=>{
 let done=0;
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-background-networking','--disable-extensions','--mute-audio']});
 const groups=[...new Set(queue.map(x=>x.sid))].map(s=>queue.filter(x=>x.sid===s)).sort((a,b)=>b.length-a.length);
 async function worker(){while(groups.length){let g=groups.shift(),bad=0;for(let x of g){await processOne(b,x);let r=JSON.parse(fs.readFileSync(path+x.id+'.json'));if([401,402,403,429,503].includes(r.status)||/CERT_|SSL_ERROR/.test(r.error||""))break;bad=r.error?bad+1:0;if(bad>=3)break;await sleep(550)}}}
 await Promise.all(Array.from({length:8},worker));await b.close();
})().catch(e=>{console.error(e);process.exit(1)})