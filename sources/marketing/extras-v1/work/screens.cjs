const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{let b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
try{let ctx=await b.newContext({offline:true}),p=await ctx.newPage();p.on('pageerror',console.error)
await p.goto(pathToFileURL(path.resolve('Stage_Marketing_Research/02_Визуальная_библиотека/screens.html')).href);
console.log(await p.locator('#info').innerText());assert.equal(await p.locator('article').count(),48);
assert(await p.locator('article img').first().evaluate(i=>i.naturalWidth>0));
await p.locator('#more').click();assert.equal(await p.locator('article').count(),96);await p.locator('#q').fill('CIS37');console.log(await p.locator('#info').innerText());assert(await p.locator('article').count()>0);await p.locator('#q').fill('');await p.locator('#agency').selectOption({index:2});console.log(await p.locator('#info').innerText());assert(await p.locator('article').count()>0)
}finally{await b.close()}})()
