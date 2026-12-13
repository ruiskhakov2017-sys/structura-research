from data import *
obj=dict(P=P,I={k:r['industry'] for k,r in I.items()},T={k:r['business_type'] for k,r in T.items()},c=countries,ms=list(ms.values()),E=E,reasons=reasons,cov=cov,cards=dict(zip(ms,cards)),src=src)
save('08_Dashboard/index.html',(w/'index.html').read_text('utf-8').replace('__DATA__',json.dumps(obj,ensure_ascii=False).replace('<',r'\u003c')))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport={'width':1400,'height':960})
 errors=[];page.on('pageerror',lambda x:errors.append(str(x)));page.route('http**://**',lambda r:r.abort())
 page.goto(Path('08_Dashboard/index.html').resolve().as_uri())
 assert page.locator('.row').count()==len(P),errors
 page.screenshot(path='work/preview/home.png')
 page.locator('#find').fill('R007')
 assert page.locator('.row').count()==1
 page.locator('.row').first.click()
 assert page.locator('#body a').count()>=1
 page.locator('dialog button').click()
 page.locator('#reset').click()
 page.locator('#c').select_option(label='Беларусь')
 page.locator('#i').select_option(label='Электронная коммерция')
 page.locator('#t').select_option(label='продавцы маркетплейсов')
 page.locator('#d').select_option(label='Склад')
 page.locator('#g').select_option(label='C')
 assert page.locator('.row').count()>=1
 page.locator('#reset').click()
 page.locator('#mode').select_option(index=4)
 assert page.locator('.row').count()==8
 page.locator('#sort').select_option(index=1)
 page.locator('#reset').click()
 for j in [1,2,3]:
  page.locator('nav button').nth(j).click()
  print('tab',j,page.locator('tbody tr').count())
  assert page.locator('tbody tr').count()==[0,len(I),len(econ),len(cov)][j]
 page.locator('#reset').click()
 for p in P:
  assert page.evaluate("p=>{openP(p);let n=document.getElementById('body').querySelectorAll('article').length;document.getElementById('card').close();return n}",p)==len(groups[p])
 assert not errors,errors
 print('Offline OK')
 b.close()
