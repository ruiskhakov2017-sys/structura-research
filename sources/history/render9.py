from pathlib import Path
import re, json, os, sys, csv, io, hashlib, requests, time, collections, math
from urllib.parse import urljoin,urlparse
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
base='https://structuracorp.ru'
cache=Path('_structura_review'); saved=cache/'test9';saved.mkdir(exist_ok=True)
out=Path('STRUCTURA_6_дизайнов');out.mkdir(exist_ok=True)
def u(k,n):return base+'/'+dict(h='',m='manufacturing',l='logistics',c='clinics')[k]+'?v='+str(n)
def html(k,n):return (saved/(k+str(n)+'.html')).read_text(encoding='utf-8-sig')
def soup(k,n):return BeautifulSoup(html(k,n),'html.parser')
def getpair(v):
 k,n=v; path=saved/(k+str(n)+'.html');url=u(k,n)
 try:
  if not path.exists():
   r=requests.get(url,timeout=18)
   if not r.ok:return (v,r.status_code)
   path.write_bytes(r.content)
   (saved/(k+str(n)+'.url')).write_text(r.url,encoding="utf-8")
  s=soup(k,n);return k+str(n),len(html(k,n)),s.title.get_text(strip=True)[:55] if s.title else '',[(z.get('src'),z.get('data-variant'))for z in s.find_all('script',src=True)][:9], [h.get_text(' ',strip=True)[:120]for h in s.select('h1')][:1]
 except Exception as e:return (v,str(e)[:150])
def bunch(ls,f=getpair,wn=4):
 with ThreadPoolExecutor(wn)as pool:
  for a in pool.map(f,ls):print(a,flush=True)

from playwright.async_api import async_playwright
import asyncio
assets=saved/'static';assets.mkdir(exist_ok=True)
shots=out/'Экраны';shots.mkdir(exist_ok=True)
md=saved/'dom';md.mkdir(exist_ok=True)
snapshot=r"""() => {
let many=s=>[...document.querySelectorAll(s)],data=z=>{let b=z.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height),Math.round(b.width),z.id||'',(z.innerText||z.value||z.placeholder||'').trim().replace(/\s+/g,' ').slice(0,200),z.getAttribute('href')||'',z.getAttribute('type')||'']};
return {width:innerWidth,height:innerHeight,w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,scrollY:scrollY,text:document.body.innerText.trim(),variant:document.querySelector('script[data-variant]')?.getAttribute('data-variant'),head:many('h1,h2,h3').map(data).filter(x=>x[1]&&x[2]),ctrl:many('a,button,input,textarea,select,form,summary,[role="button"]').map(data).filter(x=>x[1]&&x[2]),ranges:many('input[type=range]').map(data),images:many('img').filter(x=>x.clientWidth&&x.clientHeight&&!x.naturalWidth&&x.getBoundingClientRect().top<innerHeight).map(x=>x.src.slice(0,115)),goals:window.check9,logs:window.in9}
}"""
init=r"""window.check9=[];window.in9=[];window.ym=function(id,t,r,...etc){if(t==='reachGoal')window.check9.push([r,Math.round(performance.now())])};window.addEventListener('input',e=>{if(e.target.type==='range')window.in9.push([e.target.id,e.isTrusted,Math.round(performance.now())])},true)"""
def apath(n,url):return assets/(str(n)+'_'+hashlib.sha1(url.encode()).hexdigest()[:16]+Path(urlparse(url).path).suffix[:8])
async def setup(browser,n,mob):
 opts=dict(viewport=({'width':390,'height':844} if mob else {'width':1440,'height':900}),locale='ru-RU',timezone_id='Europe/Moscow',service_workers='block',is_mobile=mob,has_touch=mob,device_scale_factor=1)
 if mob:opts['user_agent']='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Mobile Safari/537.36'
 cc=await browser.new_context(**opts)
 await cc.add_cookies([{'name':'structura_v','value':str(n),'url':base+'/'}])
 await cc.add_init_script(init)
 errors=[]
 async def routing(route):
  req=route.request;url=req.url;parts=urlparse(url)
  try:
   if not (parts.hostname=='structuracorp.ru' and req.method=='GET') or req.resource_type in ['websocket','eventsource','ping','xhr','fetch','media'] or 'lead.php' in parts.path:
    return await route.abort()
   if req.resource_type=='document':
    routekey=next((k for k in 'hmlc' if u(k,n)==url),None)
    if not routekey:return await route.abort()
    return await route.fulfill(content_type='text/html; charset=utf-8',body=(saved/(routekey+str(n)+'.html')).read_bytes())
   f=apath(n,url);mf=assets/(f.name+'.meta')
   if (not f.exists()) or (not mf.exists()):
    resp=await route.fetch(timeout=19500,max_redirects=0)
    if resp.status!=200:
     errors.append([parts.path,resp.status]);return await route.fulfill(response=resp)
    body=await resp.body();tp=resp.headers.get('content-type','application/octet-stream')
    f.write_bytes(body);mf.write_text(json.dumps([url,tp]),encoding='utf-8')
   tp=json.loads(mf.read_text(encoding="utf-8"))[1]
   return await route.fulfill(content_type=tp,body=f.read_bytes())
  except Exception as e:
   errors.append([url,str(e)[:95]])
   try:await route.abort()
   except: pass
 await cc.route('**/*',routing)
 return cc,errors
async def inspect9(browser,n,k,mob):
 key=k+str(n)+('p' if mob else 'd')
 cc,errors=await setup(browser,n,mob);p=await cc.new_page()
 p.on('pageerror',lambda e: errors.append([key,str(e)[:128]]))
 p.set_default_timeout(12000)
 try:
  try:await p.goto(u(k,n),wait_until='load',timeout=34000)
  except Exception as e:errors.append(str(e)[:145])
  try:await p.evaluate('()=>Promise.race([document.fonts.ready,new Promise(resolve=>setTimeout(resolve,3000))])')
  except:pass
  await p.wait_for_timeout(1750)
  meta=await p.evaluate(snapshot)
  meta['errors']=errors;meta['key']=key
  await p.screenshot(path=str(shots/(key+'.jpg')),quality=85,timeout=14000)
  if k!='h' and not mob:
   target=p.locator('input[type=range]:visible')
   if await target.count():
    inp=target.first
    try:
     await inp.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
     await p.wait_for_timeout(530)
     meta['beforeslide']=await p.evaluate('()=>({goals:check9,inputs:in9,text:document.body.innerText.trim()})')
     oldv=await inp.input_value()
     await inp.focus(timeout=2000);await p.keyboard.press('ArrowRight');await p.wait_for_timeout(320)
     if oldv==await inp.input_value(): await p.keyboard.press('ArrowLeft')
     await p.wait_for_timeout(350)
     meta['afterslide']=await p.evaluate('()=>({goals:check9,inputs:in9,text:document.body.innerText.trim()})')
     await p.screenshot(path=str(shots/(key[:2]+'k.jpg')),quality=82,timeout=10000)
    except Exception as e:errors.append(['slider',str(e)[:80]])
  (md/(key+'.json')).write_text(json.dumps(meta,ensure_ascii=False),encoding='utf-8')
  print(key,meta['variant'],meta['w'],meta['h'],len(meta['text']),len(meta['ctrl']),len(errors),str(errors[:1])[:110],str(meta['goals'])[:45],flush=True)
 except Exception as e:print('EX',key,str(e)[:195],flush=True)
 finally:await cc.close()
async def run9(ns,ks='mhlc',mobile=(False,True)):
 async with async_playwright() as pw:
  br=await pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking'])
  sem=asyncio.Semaphore(3)
  async def runn(n):
   async with sem:
    for k in ks:
     for mob in mobile:
      tag=k+str(n)+('p'if mob else 'd')
      if not (md/(tag+'.json')).exists():await inspect9(br,n,k,mob)
  await asyncio.gather(*[runn(n)for n in ns]);await br.close()
