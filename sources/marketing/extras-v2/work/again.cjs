process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY='1';
const {chromium}=require('playwright'),fs=require('fs');
const out='Stage_Marketing_Research/13_Screenshots/', path='work/target/';
fs.mkdirSync(path,{recursive:true});
const pause=t=>new Promise(r=>setTimeout(r,t));
const readings=new Map();
for(const group of ['cis','world']){
 const content=fs.readFileSync('Stage_Marketing_Research/14_Database/expert_'+group+'.jsonl','utf8').trim().replace(/^\uFEFF/,'').split(/\r?\n/);
 content.forEach((l,i)=>{if(!l.trim())return;const x=JSON.parse(l);const url=x.url.split('#')[0];if(!readings.has(url))readings.set(url,[]);readings.get(url).push({key:group+(i+1),quote:x.quote,title:x.title});});
}
const queue=[["https://aisistema.ru/", [{"key": "cis6", "quote": "7 из 180 строк требуют внимания", "title": "Показать работу, которая останется человеку"}]], ["https://aiagenten.no/ai-agent", [{"key": "more232", "quote": "faste pakker — én passer deg Starter — fra 6", "title": "Один агент и одна задача для проверки ценности"}]], ["https://futureaisolutions.de/ki-tools/", [{"key": "web0816", "quote": "KI Tool Finder", "title": "Инструмент на каждый узкий вопрос"}]], ["https://olai.com/vibecoding-tools/bolt-zu-saas", [{"key": "more136", "quote": "Wir implementieren Stripe nach bewährten Mustern: Webhooks mit Signaturprüfung, Idempotenz", "title": "У платёжной интеграции названа проверка подписи уведомления"}]], ["https://pinschercrm.ru/", [{"key": "cis42", "quote": "Менеджеры забывали про клиентов с отложенной потребностью", "title": "Разбудить отложенный спрос через забытый звонок"}]], ["https://vverh.digital/razrabotka/ii-agent/", [{"key": "more40", "quote": "помогаем оптимизировать бюджет на токены. Услуги Примерная стоимость от 150", "title": "Простой агент от 150 тысяч рядом с расходом токенов"}]], ["https://markovate.com/", [{"key": "more1", "quote": "Intelligence, Engineered for Impact", "title": "Отрасли сразу под общим обещанием об ИИ"}]], ["https://ki-agentur.com/", [{"key": "more119", "quote": "Manuelle Prozesse werden mit wachsendem Geschäft immer teurer und fehleranfälliger", "title": "Рост ручной работы связан с ценой ошибки"}]], ["https://izzy.agency/en/", [{"key": "more199", "quote": "Pick the one that's you. \"Build without a CTO.\"", "title": "Выбор собственной ситуации с вариантом запуска без технического директора"}]], ["https://alicelabs.ai/en/case", [{"key": "more208", "quote": "60 hours to 3 minutes per document with AI automation", "title": "Резкий переход от часов к минутам на документ"}]], ["https://koktem-ai.kz/", [{"key": "more44", "quote": "УСЛУГИ Наши услуги Разработка чат-ботов WhatsApp, Instagram, Telegram от 150", "title": "Популярные каналы перечислены рядом с ценой чат-бота"}]], ["https://connex.digital/", [{"key": "more56", "quote": "Bring AI to your team without hiring FTE Engineers 👉", "title": "Доступ к инженерам без найма в штат"}]], ["https://berezovski.by/", [{"key": "cis18", "quote": "Личное участие", "title": "Персональная ответственность исполнителя"}]], ["https://www.fiive.se/sectors/industry", [{"key": "more209", "quote": "Vi bygger system som kopplar samman olika produktionssteg och minskar", "title": "Связь между стадиями производства"}]], ["https://team400.ai/", [{"key": "more113", "quote": "on scope and complexity. Our Fast Packages start from $25,000", "title": "Быстрые пакеты выделены для узких задач"}]], ["https://scaleops.be/booking/", [{"key": "more171", "quote": "Top, geboekt voor vrijdag! SCALEOPS BOOKING Alles inbegrepen. €59 per", "title": "Фиксированная подписка без комиссии за запись"}]], ["https://www.contournement.io/formations/en-autonomie/en-autonomie-zapier-de-a-a-z", [{"key": "more189", "quote": "(accès à vie) à partir de 1080€ TTC Contournement Université", "title": "Доступ к курсу на весь срок отдельно от подписки"}]], ["https://levelupstudio.io/pricing", [{"key": "more205", "quote": "or pay by the hour. Ongoing work from 500 kr", "title": "Поштучные изменения и советы по часовой ставке"}]], ["https://devai.no/nettside-pris", [{"key": "more227", "quote": "vi går gjennom sider, innhold og funksjoner. START Fra 18", "title": "В базовый комплект входит до трёх страниц"}]], ["https://www.ostracon.ai/ai-agency-uk/", [{"key": "more254", "quote": "agency before you sign . 4–5 weeks · from £25,000", "title": "Стратегия ИИ ограничена четырьмя–пятью неделями и порогом цены"}]], ["https://pugliai.com/en/ai-investment.html", [{"key": "more276", "quote": "your ROI An AI project with PugliAI costs from €15,000", "title": "Уровни проекта от трёхмесячного ускорителя до крупной программы"}]], ["https://www.vatech.io/", [{"key": "more296", "quote": "access. How do you price projects? Projects start at $2,000", "title": "Стартовая цена проекта рядом с описанием первого этапа"}]], ["https://osmi-it.ru/ml-develop/", [{"key": "more34", "quote": "МОЖНО ЛИ ВНЕДРИТЬ ML, ЕСЛИ ДАННЫХ НЕМНОГО ИЛИ ОНИ РАЗРОЗНЕННЫЕ?", "title": "Вопрос о малом объёме разрозненных данных"}]], ["https://oxem.ru/dev/", [{"key": "more41", "quote": "вплоть до надписей на кнопках Стоимость Корпоративный сайт от 2", "title": "Корпоративный сайт и MVP получают разные пороги"}]], ["https://neurox.asia/", [{"key": "more45", "quote": "24/7.» Г Гульнара Сейткали Управляющая медицинской клиникой СТОИМОСТЬ От 65", "title": "Комментарий о зависимости цены от параметров рядом с порогом в тенге"}]], ["https://vanwebdev.ca/product/infrastructure-planning/", [{"key": "more99", "quote": "Our Mission About Gallery Sovereign Infrastructure Brief Starting at $3,000", "title": "Инфраструктурный бриф с отдельной стартовой суммой"}]], ["https://bridgesuae.com/", [{"key": "web2206", "quote": "AI Automation", "title": "Длинное меню с отдельным входом в автоматизацию"}]], ["https://evoya.ai/en/", [{"key": "more138", "quote": "Transparent prices without hidden costs", "title": "Обещание прозрачности цены без скрытых расходов"}]]];
async function run(b,[url,items]){
 const dest=path+'again-'+items[0].key+'.json';let d={url,items,shots:[]};
 if(fs.existsSync(dest))return;
 const ctx=await b.newContext({viewport:{width:1440,height:950},serviceWorkers:'block',acceptDownloads:false});
 const deadline=setTimeout(()=>ctx.close().catch(()=>{}),61000);
 try{
 const p=await ctx.newPage();p.setDefaultTimeout(7500);
 await ctx.route('**/*',r=>(['GET','HEAD','OPTIONS'].includes(r.request().method())&&r.request().resourceType()!=='media'?r.continue():r.abort()).catch(()=>{}));
 const res=await p.goto(url,{waitUntil:'commit',timeout:24500});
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
 const buffer=await p.screenshot({type:'jpeg',quality:86,timeout:12000});
 fs.writeFileSync(out+file,buffer);
 d.shots.push({file,pos,...match,t:x.title,lines:x.quote,key:x.key});
 }
 }catch(e){d.error=e.message.slice(0,160)}
 finally{clearTimeout(deadline);await ctx.close().catch(()=>{});fs.writeFileSync(dest,JSON.stringify(d))}
}
(async()=>{const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
async function worker(){while(queue.length)await run(b,queue.shift())}
await Promise.all([worker(),worker(),worker(),worker()]);await b.close()})()
