const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{let b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
try{let ctx=await b.newContext({offline:true,viewport:{width:1370,height:940}}),p=await ctx.newPage();p.on('pageerror',console.error)
const open=async f=>p.goto(pathToFileURL(path.resolve(f)).href)
await open('00_Открыть.html');assert.equal(await p.locator('.tiles a').count(),8);await p.screenshot({path:'work/bundle_home.png'});await p.locator('.tiles a').nth(0).click();assert.equal(await p.locator('a[target="_blank"]').count(),100);assert.equal(await p.locator('section').count(),11)
await p.locator('nav a').nth(3).click()
const count=async n=>assert.equal(await p.locator('tbody tr:visible').count(),n)
await count(74);await p.locator('#s').selectOption({label:'Без карточки'});await count(34);await p.locator('#c').selectOption({label:'Россия'});await count(22);await p.locator('#clr').click();await p.locator('#cost').check();await count(52);await p.locator('#clr').click();await p.locator('#q').fill('Belitsoft');await count(1)
await p.setViewportSize({width:390,height:844});for(const f of ['00_Открыть.html','Обзор/Три_страны.html','Обзор/Ответ.html','Обзор/Дальнейшее_исследование.html']){await open(f);assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),f)}
console.log('PASS offline home, answer, region index, 74/34/22/52 and mobile')
}finally{await b.close()}})()
