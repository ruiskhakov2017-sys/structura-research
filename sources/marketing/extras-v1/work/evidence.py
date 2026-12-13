from crawl import *
from features import cleanquote
def dump(path,rows):
 with path.open('w',encoding='utf-8-sig',newline='')as f:
  output=csv.DictWriter(f,fieldnames=rows[0]);output.writeheader();output.writerows(rows)
w=get(Path('work/pack.json'))
F=w['marketing_findings'];P=w['researched_pages'];S=w['screenshots'];A=w['agencies'];H=w['sites'];M={r['id']:r for r in F}
pmap={p['pid']:p for p in P}
def raw(p):
 pid=p['pid'];f=p['sid'] if pid.endswith('-00') else pid
 return [get(cache/(pid+'.json')),get(Path('work/render')/(f+'.json'))]
def review():
 prev=collections.defaultdict(list)
 for f in Path('work/target').glob('*.json'):
  r=get(f);prev[norm(r['url'])].append(r)
 ranks=list(csv.DictReader((db/'rankings.csv').open(encoding='utf-8-sig')))
 print(ranks[0])
 rows=[]
 for f in F:
  id=f['id'];p=pmap[f['pid']];u=norm(f['url']);q=cleanquote(f['quote'])
  assert norm(p['url'])==u
  if f['shot']:assert any(s['file']==f['shot'][3:] and s['pid']==p['pid'] for s in S)
  a,b=raw(p);ids=[r for r in prev[u]]
  def match(data):return bool(q) and q in cleanquote(data.get('text',''))
  def imgmatch(data):return bool(q) and any(i['file']==f['filename'] and q in cleanquote(i.get('lines','')) for i in data.get('shots',[]))
  shotMatch=imgmatch(b)
  result=[k for k,y in [('Текст',match(a)),('Браузер',match(b)),('Целевой просмотр',any(match(d) for d in ids)),('Блок кадра',shotMatch)] if y]
  if not result and id.startswith('PLUS'):print('Check',id);result.append('Проверить при повторном обращении')
  if not result:result.append({'WORLD31':'Веб-версия, строка 121','WORLD35':'Веб-версия, строка 243','WEB0816':'Веб-версия, строка 79','WEB2012':'Веб-версия, строка 256','WORLD23':'Веб-версия, строка 23','WORLD24':'Веб-версия, строки 65 и 131','UX9':'Прочитано на W1-42-b2.jpg в поле комментария','WEB2206':'Повторно найден в индексированной версии главной. Прямой повторный запрос без ответа'}.get(id,'Нужна сверка'))
  rows.append(dict(id=id,pid=f['pid'],agency=f['agency'],url=f['url'],quote=f['quote'],match=' · '.join(result),shot=f['shot'],scope='Фрагмент в разметке видимой области' if shotMatch else 'Раскрытый ответ FAQ' if (Path('work/faq')/(id+'.json')).exists() else 'Целевая прокрутка к блоку' if f['filename'].startswith('EX-') else 'Иллюстрация к странице' if f['shot'] else 'Только текст'))
 dump(pr/'Verification.csv',rows)
 print(len(rows),sum(bool(r['match'])for r in rows),sum('области' in r['scope']for r in rows))
if __name__=='__main__':review()
