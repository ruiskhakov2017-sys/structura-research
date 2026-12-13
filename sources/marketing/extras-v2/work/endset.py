from crawl import *
r=list(csv.DictReader((pr/'Queue_By_URL.csv').open(encoding='utf-8-sig')))
dest=root/'19_Проверка_очереди';dest.mkdir(exist_ok=True)
Path('work/late').mkdir(exist_ok=True)
jobs=[];skiplog={}
for x in r:
 if x['status']!='Вне прямой проверки':continue
 s=x['sid'];u=x['url'];p=up.urlparse(u).path;why=''
 if s=='W2-20-17':why='Системная ошибка проверки сертификата в ветке. Защита оставлена включённой.'
 if s=='W2-13-13':why='Серия ответов 503. Ветку не нагружали повторно.'
 if re.search(r'/\.|/logout|/sign-?in\b|/auth\b|/accounts?(/|$)|/api/|/admin|/signup|/login|\.txt$',p,re.I):why='Служебный путь'
 if '/projects/projects/'in p:why='Повтор пути projects. Структурный дубль.'
 if s=='W2-22-15'and not re.search('brand|tower|hotel|lift-africa|delight|tobacco|hoop-mountain|school|clinic|cargo|trading|group|motors|hospital|real-estate|resort|investment|institute',p):why='Повтор ссылки меню под префиксом projects или ветка с серией 404.'
 if why:skiplog[x['id']]=why;continue
 jobs.append(dict(id=x['id'],aid=x['aid'],sid=s,url=u,kind=x['kind'],deep=True))
q=Path('work/latejobs.json');q.write_text(json.dumps(jobs,ensure_ascii=False),'utf8')
Path('work/lateskip.json').write_text(json.dumps(skiplog,ensure_ascii=False),'utf8')
code=Path('work/visual.cjs').read_text('utf8').replace('13_Screenshots/','19_Проверка_очереди/').replace("path='work/render/'","path='work/late/'").replace("if(process.argv[2]?.includes('remainingtypes'))","if(false)").replace('x.deep?(process.argv[2]?.includes(\'remainingtypes\')?2:4)','x.deep?2').replace('timeout:14500','timeout:20000')
code=code[:code.index(' async function worker()')]+""" const groups=[...new Set(queue.map(x=>x.sid))].map(s=>queue.filter(x=>x.sid===s)).sort((a,b)=>b.length-a.length);
 async function worker(){while(groups.length){let g=groups.shift(),bad=0;for(let x of g){await processOne(b,x);let r=JSON.parse(fs.readFileSync(path+x.id+'.json'));if([401,402,403,429].includes(r.status))break;bad=r.error?bad+1:0;if(bad>=3)break;await sleep(550)}}}
 await Promise.all(Array.from({length:8},worker));await b.close();
})().catch(e=>{console.error(e);process.exit(1)})"""
Path('work/late.cjs').write_text(code,'utf8')
print(len(jobs),collections.Counter(x['sid']for x in jobs))
