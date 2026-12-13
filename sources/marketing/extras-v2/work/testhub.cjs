const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{let b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
try{const p=await b.newPage({offline:true,viewport:{width:1366,height:900}});p.setDefaultTimeout(5000);let issues=[];p.on('pageerror',e=>issues.push(e.message));const go=async x=>p.goto(pathToFileURL(path.resolve(x)).href);
const section='Stage_Marketing_Research/18_STRUCTURA/';
await go('00_Открыть.html');await p.screenshot({path:'work/hub.jpg'});await p.locator('.books a').first().click();assert.equal(await p.locator('nav button').count(),3)
await go(section+'Регионы.html');let size=async n=>assert.equal(await p.locator('tbody tr:visible').count(),n)
await size(74);await p.selectOption('#which','1');await size(53);await p.selectOption('#where','Россия');await size(34);await p.selectOption('#where','Беларусь');await size(7);await p.selectOption('#where','Казахстан');await size(12);
await go(section+'Выводы.html');assert.equal(await p.locator('a[href*="#finding="]').count(),100);console.log('links',await p.locator('a[href^="http"]').count());
for(let r of ['00_Открыть.html',...['Демо','Выводы','Практика','Передача','Цены','Маршруты','Регионы'].map(t=>section+t+'.html'),'Stage_Marketing_Research/19_Проверка_очереди/index.html']){
await p.setViewportSize({width:390,height:844});await go(r);let width=await p.evaluate(()=>document.documentElement.scrollWidth);console.log(r.slice(-20),width)
}
assert.deepEqual(issues,[]);console.log('PASS')}finally{await b.close()}})()