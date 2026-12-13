from evidence import *
items=[]
for j,ft in enumerate(['Калькулятор','Квиз','Интерактивная демонстрация','Каталог сценариев']):
 idx={}
 for s in w['signals']:
  if s['feature']!=ft:continue
  p=pmap[s['pid']]
  widgets=json.loads(p['widgets'] or '{}');score=0
  if p['kind']==ft or (j==3 and p['kind']=='Каталог'):score+=9
  if j==3 and re.search('use.case|cases|catalog|solutions|example|scenarios|шаблоны|решения|catalogue|продукт|автоматизац|voorbeelden',p['url']+p['h1'],re.I):score+=4
  if j<3 and widgets:score+=3
  if p['nShots']:score+=3
  if j<3 and any('range' in t.lower() for t in widgets):score+=6
  if p['formCount'] and j<3:score+=1
  if p['kind']=='Главная':score+=2
  if s['aid'] not in idx or score>idx[s['aid']][0]:
   idx[s['aid']]=(score,dict(feature=ft,aid=s['aid'],agency=s['agency'],pid=s['pid'],url=s['url'],text=s['fragment'],h=p['h1'],widgets=widgets,shot=p['firstShot']))
 for n,(score,el) in enumerate(sorted(idx.values(),key=lambda x:-x[0]),1):
  el['id']='CQDK'[j]+str(n);items.append(el)
Path('work/cand.json').write_text(json.dumps(items,ensure_ascii=False),'utf8')
