from pathlib import Path
import os,json,csv,html,re,urllib.parse
from collections import Counter
home=Path('Обзор')
base=Path('Stage_Marketing_Research')
E=html.escape
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def save(p,data):p.write_text(data,encoding='utf8')
style="""*{box-sizing:border-box}html{background:#f2f5f6;color:#173142;font:17px/1.53 'Segoe UI',Arial,sans-serif;scroll-padding-top:12px}body{max-width:1070px;margin:auto;padding:0 24px 48px}header{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:25px 0;color:#315b68;font-size:14px}header strong{letter-spacing:2px;color:#0c615e}nav{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px}a{color:#005d8a;text-decoration-color:#9bbfce;text-underline-offset:3px}a:hover{color:#098578}main{background:white;border:1px solid #d5e0e2;border-radius:16px;padding:35px 48px;box-shadow:0 12px 40px #19313e08}.intro{background:#10364a;color:white;padding:34px 40px;margin:-35px -48px 30px;border-radius:15px 15px 0 0}.intro small{color:#99dbce;letter-spacing:1.6px;font-weight:600}.intro h1{max-width:860px;font-weight:650;font-size:2.1rem;color:#fff;line-height:1.16;letter-spacing:-.02em;margin:.45em 0}.intro p{max-width:780px;color:#e6eeef;margin:0}.intro a{color:white}h2{font-size:1.53rem;line-height:1.23;margin:1.6em 0 .7em;color:#10364a;letter-spacing:-.015em;border-top:1px solid #c5d5d8;padding-top:21px}h3,h4{font-size:1.22rem;line-height:1.32;color:#116663}p{margin:12px 0 16px}ul,ol{padding-left:22px}li{margin:6px 0}blockquote{padding:10px 24px;margin:18px 0;background:#e8f4f1;border-left:4px solid #118074}blockquote p{margin:4px 0}.scroller{overflow-x:auto;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:.94rem}th{background:#143f54;color:white;text-align:left;font-weight:600}th,td{padding:10px 12px;vertical-align:top}td{border-bottom:1px solid #dfe7ea}tr:nth-child(even)td{background:#f2f7f7}.books{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.books p{background:#f1f6f7;padding:15px;margin:0;border-left:3px solid #258c82}.books a{display:block;font-size:.86em;margin-top:8px;overflow-wrap:anywhere}.toc{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px 16px;padding:0 0 20px}.toc a{font-size:15px}.btns{display:flex;align-items:center;flex-wrap:wrap;gap:9px;margin:10px 0}button,input,select{font:inherit;padding:8px 11px;background:white;border:1px solid #90abaf;border-radius:8px}button{background:#12665e;color:white;cursor:pointer}.small{color:#456373;font-size:.9em}.focus{display:block;font-size:1.17rem;font-weight:600}.country td:last-child{min-width:170px}.country a{overflow-wrap:anywhere}.country td:nth-child(3),.country td:nth-child(4){text-align:center}.country th{vertical-align:bottom}.country{font-size:.87rem}.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px}.tiles a{display:block;padding:18px 22px;background:#eef5f5;border:1px solid #d6e5e6;border-radius:12px;text-decoration:none}.tiles a:hover{background:#dff0ed}.tiles b{display:block;color:#0c5d60;font-size:1.14rem}.tiles span{color:#345166;display:block;font-size:.93rem;margin-top:5px}footer{margin-top:24px;padding-top:12px;font-size:.8rem;color:#54717c}
@media(max-width:720px){body{padding:0 10px 15px}main{padding:18px}.intro{margin:-18px -18px 18px;padding:20px}.intro h1{font-size:1.65rem}h2{font-size:1.32rem}.toc,.books,.tiles{grid-template-columns:1fr}td,th{font-size:.86rem;padding:8px}input,select{max-width:100%}}
@page{size:A4;margin:16mm 15mm 17mm}
@media print{html{background:white;font:10.1pt/1.35 Arial;color:#173142;-webkit-print-color-adjust:exact;print-color-adjust:exact}body,main{max-width:none;padding:0;margin:0;border:0;box-shadow:none}header,.toc,.btns,footer,.noprint{display:none}.intro{margin:0 0 14pt;padding:15pt 18pt;border-radius:0}.intro h1{font-size:21pt;color:white}.intro p{font-size:10pt}.intro small{font-size:8pt}h2{border:0;font:700 17.6pt/1.17 Arial;padding:0;margin:0 0 10pt}h3,h4{margin:11pt 0 6pt;font-size:13pt}h2,h3,h4{break-after:avoid}p{margin:5pt 0 8pt}li{margin:3pt 0}ul,ol{margin:5pt 0 8pt}.scroller{overflow:visible;margin:7pt 0 10pt}table{font:9.5pt/1.25 Arial}th,td{padding:4.7pt 6pt}tr,blockquote,.books p{break-inside:avoid}thead{display:table-header-group}.books{gap:4pt 8pt}.books p{padding:4pt 6pt;font-size:9.4pt}.books a{margin-top:1pt}blockquote{padding:7pt 12pt;margin:8pt 0}.answer section:not(#s1){break-before:page}.answer #s4 table{font-size:9pt}.answer #s4 td{padding:3.3pt 5pt}.answer #s1 table{font-size:9pt}.answer #s1 td{padding:3.5pt 5pt}.answer #s2 td{padding:4pt 6pt}.answer #s7 td{padding:3.9pt 5pt}.answer #s10 td{padding:3pt 6pt}.answer #s10 p{margin:4pt 0 6pt}.answer #s10 h3{margin:8pt 0 4pt}.answer #s10 ul,.answer #s10 ol{margin:4pt 0}.answer #s10 li{margin:1pt 0}.answer #s10{font-size:9.7pt}.plan h2{margin-top:12pt}.plan #s3{break-before:page}.plan td{padding:5pt 6pt}.plan{font-size:10pt}a.local{color:#174f60;text-decoration:none}a{text-decoration:none}#s3 p{font-size:1.04em}.answer #s1,.answer #s2,.answer main>p{font-size:9.55pt;line-height:1.25}.answer #s1 p,.answer #s2 p,.answer main>p{margin:4pt 0 5pt}.answer #s1 td,.answer #s2 td{padding:3pt 5pt}.answer .books p{margin:0!important;padding:3pt 6pt;font-size:9pt}.answer .intro{padding:10pt 14pt;margin-bottom:8pt}.answer .intro h1{font-size:18pt;margin:5pt 0}.answer #s1 table{line-height:1.2}.answer #s1 h3{margin:6pt 0 4pt}.answer #s10 h3:nth-of-type(3){break-before:page}.plan #s3,.plan #s4,.plan #s5,.plan #s6{font-size:9.6pt;line-height:1.27}.plan #s3 td{padding:3.5pt 5pt;font-size:9.2pt}.plan #s3 table{line-height:1.23}.plan #s6 li{margin:1pt 0}.plan #s6 ul{margin:0}.plan h2{font-size:15pt;margin:8pt 0}.plan p{margin:4pt 0 6pt}}
"""
def render(title,meta,summary,body,kind='answer',istop=False):
 pre='Обзор/'if istop else ''
 nav=[('00_Открыть.html' if istop else '../00_Открыть.html','Состав архива'),(pre+'Ответ.html','Выводы'),(pre+'Дальнейшее_исследование.html','Что изучать дальше'),(pre+'Три_страны.html','Три страны')]
 return '<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+E(title)+' · STRUCTURA</title><style>'+style+'</style></head><body class="'+kind+'"><header><strong>STRUCTURA</strong><nav>'+''.join(f'<a href="{u}">{n}</a>' for u,n in nav)+'</nav></header><main><div class="intro"><small>STRUCTURA　 /　 '+E(meta)+'</small><h1>'+E(title)+'</h1><p>'+summary+'</p></div>'+body+'<footer>Исследование от 12 декабря 2026 года　·　<a href="#top" onclick="window.scrollTo(0,0);return false">К началу ↑</a></footer></main></body></html>'
def fmt(line):
 def url(m):
  href=html.unescape(m[2]).strip('<>');href='../'+href.split('/Исеование/',1)[1] if '/Исеование/'in href else href
  outer=href.startswith(('http://','https://'))
  return '<a '+('target="_blank" rel="noopener"'if outer else 'class="local"')+' href="'+E(href)+'">'+m[1]+'</a>'
 out=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',url,E(line));return re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',out)
def article(fn,name,mode):
 original=(home/fn).read_text('utf8')
 lines=original.splitlines()
 result=[];toc=[];i=0;sec=0
 while i<len(lines):
  x=lines[i].strip();i+=1
  if not x or x=='---':continue
  if x.startswith('#'):
   depth=len(x)-len(x.lstrip('#'));label=x[depth:].strip()
   if mode=='plan':
    if depth==1:continue
    depth-=1
   if depth==1:
    sec+=1
    if sec>1:result.append('</section>')
    result.append(f'<section id="s{sec}">');toc.append(f'<a href="#s{sec}">{E(label)}</a>')
   result.append(f'<h{depth+1}>{E(label)}</h{depth+1}>')
   if x=='## Таблицы Excel':
    result.append('<div class="books">')
    while i<len(lines)and not lines[i].startswith('#'):
     if lines[i].strip():
      text=lines[i];i+=1
      while not lines[i].strip():i+=1
      path=re.search(r'path="(.*?)"',lines[i])[1].split('/Исеование/')[-1];result.append('<p>'+E(text)+'<a class="local" href="../'+E(path)+'">Открыть книгу '+Path(path).name[:2]+' · XLSX</a></p>')
     i+=1
    result.append('</div>')
   continue
  if x.startswith('|'):
   rows=[x]
   while i<len(lines)and lines[i].startswith('|'):rows.append(lines[i]);i+=1
   result.append('<div class="scroller"><table><thead>')
   for n,row in enumerate(rows):
    if n==1:result.append('</thead><tbody>');continue
    tag='td' if n else 'th';result.append('<tr>'+''.join('<'+tag+'>'+fmt(v.strip())+'</'+tag+'>'for v in row.strip('|').split('|'))+'</tr>')
   result.append('</tbody></table></div>');continue
  if x.startswith('>'):
   parts=[x]
   while i<len(lines)and lines[i].startswith('>'):parts.append(lines[i]);i+=1
   result.append('<blockquote>'+''.join('<p>'+fmt(l.lstrip('> '))+'</p>'for l in parts if l.lstrip('> '))+'</blockquote>');continue
  if re.match(r'^(\d+\. |- )',x):
   parts=[x]
   while i<len(lines)and re.match(r'^(\d+\. |- )',lines[i]):parts.append(lines[i]);i+=1
   tag='ul'if x.startswith('- ')else 'ol';result.append('<'+tag+'>'+''.join('<li>'+fmt(t.split(' ',1)[1])+'</li>'for t in parts)+'</'+tag+'>');continue
  result.append('<p>'+fmt(x)+'</p>')
 result.append('</section>')
 title,sub,desc=('Маркетинговое исследование для STRUCTURA','ВЫВОДЫ　 /　 12.12.2026','Полный текст ответа из чата. В браузере ссылки на материалы открываются из распакованной папки.')if mode=='answer'else ('Что ещё можно исследовать','СЛЕДУЮЩИЙ ЭТАП　 /　 12.12.2026','Какие данные уже собраны и какие решения стоит проверить в первую очередь.')
 content=render(title,sub,desc,'<div class="toc">'+''.join(toc)+'</div>'+''.join(result),mode)
 if mode=='answer':assert content.count('target="_blank"')==100 and sec==11 and content.count('· XLSX')==7
 save(home/name,content)
article('Ответ_из_чата.md','Ответ.html','answer')
article('Что_ещё_исследовать.md','Дальнейшее_исследование.html','plan')

