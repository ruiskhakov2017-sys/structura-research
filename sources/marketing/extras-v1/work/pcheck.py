from evidence import *
from features import rules
tbl={}
for s in w['signals']:
 if s['feature']!='Открытая цена':continue
 p=pmap[s['pid']];a,b=raw(p)
 for t in (b,a):
  text=clean(t.get('text',''))
  for m in list(rules['Открытая цена'].finditer(text[:39000]))[:30]:
   before=text[:m.start()].split()[-8:];after=text[m.end():].split()[:8]
   phrase=' '.join(before+[m.group()]+after)
   score=(6 if p['kind']=='Стоимость' else 3 if p['kind'] in ['Главная','Услуги'] else -2)+(6 if re.search('setup|project|starting |starting at|fixed|пилот|тариф|старт|внедрение|пакет|базовый|разработка|start|pilot|basic|ab |einmalig|precio|vanaf|desde|стоимость|abonnement|tilbud|paket|projet|preis|audit|starter|od |à partir|from |price|prezzo|package|angebot|a partir|setup|lite|fra ',phrase,re.I) else 0)+(-9 if re.search('эконом|сэконом|потер|salary|save|saving|bespaar|erspar|schade|bespar|times|revenue|kunde|client|kostenlos|waste|perdre|chatgpt|openai|profit|realised|выручк|выгода|оплатил|calcula|gagne|annual',phrase,re.I) else 0)
   if score>tbl.get(p['aid'],(-20,))[0]:
    tbl[p['aid']]=(score,dict(aid=p['aid'],agency=p['agency'],pid=p['pid'],url=p['url'],text=phrase))
data=[r for s,r in sorted(tbl.values(),key=lambda z:-z[0])]
for i,r in enumerate(data):r['id']='PR'+str(i+1)
Path('work/price.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
print(len(data))
