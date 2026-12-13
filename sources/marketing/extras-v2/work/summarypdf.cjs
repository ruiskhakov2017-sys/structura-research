const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright')
;(async()=>{const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true})
try{let ctx=await browser.newContext({offline:true}),p=await ctx.newPage()
for(const name of ['Выводы']){
 await p.goto(pathToFileURL(path.resolve('Stage_Marketing_Research/18_STRUCTURA/'+name+'.html')).href)
 await p.evaluate(()=>{for(const t of document.querySelectorAll('a:not([href^=http])'))t.removeAttribute('href')})
 await p.addStyleTag({content:'@media print{p:has(strong:first-child){break-after:avoid}p:has(+ p > a[href*="finding"]){break-after:avoid}p{margin:5pt 0} a{font-size:9pt}}'});
 await p.pdf({path:'Stage_Marketing_Research/18_STRUCTURA/'+name+'.pdf',format:'A4',printBackground:true,preferCSSPageSize:true,displayHeaderFooter:true,headerTemplate:'<div></div>',footerTemplate:'<div style="width:100%;margin:0 15mm;font:9px Arial;color:#37606B;display:flex;justify-content:space-between"><span>STRUCTURA　 /　12.12.2026</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'})
}}finally{await browser.close()}})()
