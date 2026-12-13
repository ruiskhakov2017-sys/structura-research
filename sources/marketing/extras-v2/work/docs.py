from crawl import *
import docx,os,math,textwrap,subprocess
from docx.shared import Pt,Inches,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from pypdf import PdfReader
pdfmetrics.registerFont(TTFont('T','C:/Windows/Fonts/times.ttf'))
pdfmetrics.registerFont(TTFont('B','C:/Windows/Fonts/timesbd.ttf'))
w=get(Path('work/pack.json'));M={f['id']:f for f in w['marketing_findings']};R=get(Path('work/recs.json'))
stats=w['statistics'];h=w['sites'];S=w['screenshots']
figures=dict(sites=len(h),screens=len(S),pages=len(w['researched_pages']),photos=sum(bool(r['nShots']) for r in w['researched_pages']),visual=sum(bool(x['visual']) for x in h),failed=sum(not x['pages'] for x in h),studied=len({x['aid'] for x in h if x['pages']}),findings=len(M),expert=len({r['aid'] for r in M.values()}),shots=sum(bool(f['shot']) for f in M.values()))
def link(p,url,text):
 rel=p.part.relate_to(url,RT.HYPERLINK,is_external=True);l=OxmlElement('w:hyperlink');l.set(qn('r:id'),rel)
 r=OxmlElement('w:r');prp=OxmlElement('w:rPr')
 for element,val in [('w:color','174D70'),('w:u','single'),('w:sz','20')]:
  n=OxmlElement(element);n.set(qn('w:val'),val);prp.append(n)
 t=OxmlElement('w:t');t.text=text;r.append(prp);r.append(t);l.append(r);p._p.append(l)
def refs(ids):
 used=set();res=[]
 for i in ids.split():
  f=M[i];u=f['url']
  if u in used:continue
  used.add(u);res.append((f['agency'].split(' (')[0][:28]+' '+i,u))
 return res
def export(n,title,filename,chapters):
 doc=docx.Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11)
 sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
 for style,size in [('Normal',12),('Heading 1',15),('Heading 2',13),('Title',18)]:
  st=doc.styles[style];st.font.name='Times New Roman';st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0);st.font.bold=style!='Normal'
  st.paragraph_format.line_spacing=1.1;st.paragraph_format.space_before=Pt(0);st.paragraph_format.space_after=Pt(6)
  for b in st.element.xpath('./w:pPr/w:pBdr'):b.getparent().remove(b)
  for f in st.element.xpath('./w:rPr/w:rFonts'):
   for k in list(f.attrib):
    if 'theme' in k.lower():del f.attrib[k]
 hf=sec.header.paragraphs[0];hf.add_run('STRUCTURA     /     12 декабря 2026 года').font.size=Pt(10)
 ft=sec.footer.paragraphs[0];ft.alignment=1;fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');ft._p.append(fld)
 path=root/(f'{n+1:02}_'+filename+'.pdf');can=canvas.Canvas(str(path),pagesize=letter);can.setTitle(title)
 for num,items in enumerate(chapters,1):
  y=752;can.setFillColorRGB(.20,.29,.34);can.setFont('T',10);can.drawString(72,y,'STRUCTURA     /     12 декабря 2026 года');can.drawRightString(540,y,'Исследование сайтов агентств');can.drawCentredString(306,37,str(num));y=719
  first=True
  for typ,content in items:
   if typ=='links':
    links=refs(content);p=doc.add_paragraph()
    x=72;can.setFont('T',10);can.setFillColorRGB(.05,.29,.44)
    for j,(label,url) in enumerate(links):
     if j:p.add_run('     ')
     link(p,url,label)
     ln=pdfmetrics.stringWidth(label,'T',10)
     if x+ln>540:y-=14;x=72
     can.drawString(x,y,label);can.line(x,y-1,x+ln,y-1);can.linkURL(url,(x,y-3,x+ln,y+10),relative=0);x+=ln+16
    y-=23
    continue
   if typ=='table':
    table=doc.add_table(rows=0,cols=5);table.style='Table Grid';table.autofit=False
    for co,tw in zip(table.columns,[2.72,.87,.94,.88,1.08]):co.width=Inches(tw)
    for ii,record in enumerate(content):
     tr=table.add_row()
     if not ii:tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
     for j,(s,c) in enumerate(zip(record,tr.cells)):
      cp=c.paragraphs[0];cp.paragraph_format.space_after=Pt(1);cp.paragraph_format.space_before=Pt(1);cp.alignment=2 if j else 0
      cr=cp.add_run(str(s));cr.font.size=Pt(10);cr.bold=not ii
      if not ii:
       shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E6EDF2');c._tc.get_or_add_tcPr().append(shade)
     can.setFillColorRGB(*((.88,.92,.95) if not ii else (.95,.97,.98) if ii%2 else (1,1,1)));can.rect(72,y-5,468,18,stroke=0,fill=1)
     can.setFillColorRGB(.07,.12,.15);can.setFont('B' if not ii else 'T',10.5)
     for j,(txt,x) in enumerate(zip(record,[77,318,387,449,535])):
      (can.drawString if j==0 else can.drawRightString)(x,y, str(txt))
     y-=18
    y-=12;continue
   size={'title':18,'h1':15,'h2':13,'note':10.5,'p':12}[typ]
   face='B' if typ in ['title','h1','h2'] else 'T'
   p=doc.add_paragraph(style={'title':'Title','h1':'Heading 1','h2':'Heading 2'}.get(typ,'Normal'))
   if first and num>1:p.paragraph_format.page_break_before=True
   first=False
   if typ in ['h1','h2'] and y<700:y-=7;p.paragraph_format.space_before=Pt(7)
   r=p.add_run(content);r.font.size=Pt(size)
   can.setFont(face,size);can.setFillColorRGB(.065,.09,.11)
   for line in simpleSplit(content,face,size,466):
    can.drawString(72,y,line);y-=size*1.24
   y-=6
  if y<40:print('OVERFLOW',n,num,y)
  can.showPage()
 can.save();doc.save(root/(f'{n:02}_'+filename+'.docx'))
 pdf=PdfReader(path);assert len(pdf.pages)==len(chapters)
 print(path.name,len(pdf.pages),min(len(pg.extract_text()) for pg in pdf.pages))
 Path('work/reports').mkdir(exist_ok=True)
 subprocess.run(['pdftoppm','-scale-to','720','-png',str(path),'work/reports/'+str(n)],check=True)
intro='Частичный срез по двум волнам. Получены материалы {studied} из 440 агентств. Подготовлено {findings} разборов по {expert} агентствам, включая 320 коротких карточек. Оценки пригодности показывают, что стоит проверить на аудитории STRUCTURA. Сайты продавцов не раскрывают конверсию отдельных блоков.'.format(**figures)
ch=[[('title','Как запустить сайт STRUCTURA'),('p','Я бы начал со страницы одного повторяющегося процесса. Человек видит знакомый сбой, открывает пример, проверяет ошибку и оценивает затраты. Каталог связывает эти страницы и помогает тем, кто ещё выбирает задачу.'),('p',intro),('h1','Первый сценарий для проверки'),('p','«Заказ пришёл на почту. Кто ещё раз набирает его в 1С?» Слева письмо, справа черновик. В одной строке неоднозначная единица измерения. По нажатию видно, почему программа вернула строку менеджеру. Можно скачать результат и проверить его без обращения к продавцу.'),('links','CIS37 WORLD43 WORLD30'),('h1','Как принять решение о расширении'),('p','Сначала проверять, смог ли предприниматель найти свой процесс, назвать ограничение и объяснить стоимость. Затем смотреть долю заявок с подходящим объёмом, системой и сроком. Расширять каталог стоит там, где повторяется конкретный неудовлетворённый запрос.'),('links','WORLD26 CIS3 WORLD18'),('note','В следующих разделах 28 решений для запуска студии в России, Казахстане и Беларуси. Коды возле ссылок ведут к одноимённым карточкам исследования.')]]
for start in [0,4,8,12,16,19,23,26]:
 end=next((v for v in [4,8,12,16,19,23,26,28] if v>start),28)
 row=[]
 for z in R[start:end]:
  row.extend([('h1',z['idea']),('p',z['body']),('links',z['refs'])])
 ch.append(row)
export(8,'Стратегия сайта STRUCTURA','Стратегические_рекомендации_STRUCTURA',ch)
chap=[[('title','Как агентства продают автоматизацию'),('p',intro),('h1','Что стоит перенести в первый прототип'),('p','Вход по симптому помогает начать без технического задания. Демо с намеренно спорным входом позволяет проверить границы продукта. Честный расчёт учитывает исправления, маленькие объёмы и расходы после запуска. Для студии без большого портфолио эта связка делает разговор предметным ещё до встречи.'),('links','VIS8 WORLD43 CIS31 WORLD34'),('h1','Охват и качество сведений'),('p','В двух волнах 47 и 393 записи. Проверены все 442 исходных домена. У {visual} есть пригодные снимки, у {failed} нет содержательных страниц. Разобрано по структуре и текстовым признакам {pages} уникальных страниц, для {photos} есть кадры. Сохранено {screens} снимков. У {shots} карточек есть иллюстрации.'.format(**figures)),('p','Визуальный сбор выполнен автоматически в Chrome. Для выбранных примеров дополнительно прочитаны страницы, сопоставлены кадры или проверены элементы управления. Остальной корпус служит указателем для углублённого чтения. Ни один домен пока не отмечен как полностью проверенный.'),('h1','Как пользоваться результатами'),('p','Для примеров начните с локальной библиотеки и книги 04. Для поиска по всему корпусу используйте вкладки реестров в книге 01. Точные исходные адреса, отчёты по компаниям и неподтверждённые признаки хранятся отдельно. Пустое поле указывает на недостаток сведений.')]]
for chunk in [stats[:11],stats[11:]]:
 body=[['Признак','Сигнал','Проверено','Доля','Неясно']]+[[r['feature'],r['agencies'],r['checked'],f"{100*r['rate']:.1f}%".replace('.',','),r['unknown']] for r in chunk]
 chap.append([('h1','Какие признаки содержат изученные страницы'),('p','Единица учёта — агентство. В колонке «Сигнал» указано число агентств, у которых алгоритм нашёл формулировку или ссылку. В «Проверено» входят они и агентства с главной и минимум двумя дополнительными страницами одного домена. Остаток до 440 показан отдельно.'),('table',body),('h2','Как интерпретировать доли'),('p','Это доли найденных текстовых признаков в обследованной части базы. Одно упоминание стоимости может относиться к сторонней лицензии. Ссылка на кейсы не подтверждает наличие подробной истории клиента. Упоминание теста не доказывает, что опрос можно закончить онлайн.'),('p','Многоязычные правила и классификация адресов дают и пропуски, и ложные срабатывания. Сравнение стран по этим числам было бы ненадёжным. Проверка конкретной строки начинается с ID страницы в site_matrix.csv и краткого фрагмента в signals.csv.')])
for block in Path('work/reporttext.txt').read_text('utf8').strip().split('\n'):
 if '|' in block:
  title,ids=block.split('|');chap.append([('h1',title)]);continue
 chap[-1].append(('p',block))
 if len(chap[-1])==3:
  chap[-1].append(('links',ids))
  picks=[M[i] for i in ids.split() if M[i]['filename']]
  if picks:
   example=picks[0];chap[-1]+=[('h2','Что проверить в прототипе'),('p',example['adapt']+' '+example['example']),('note','Визуальная опора — '+example['agency']+', карточка '+example['id']+'. '+example['hypothesis'])]
chap.append([('h1','Метод и пределы проверки'),('p','Карта содержит 22 национальные папки и список первой волны. Строки связаны с исходным номером и файлом. Два дополнительных домена принадлежат парам WebSeed и AI Агентство, 2UP и Ragia. У 2UP Ragia указана среди собственных продуктов. В AI Агентстве есть указание на разработку студии Вебсид.'),('links','VISB11 VISB12'),('p','Система сохраняла заголовки, ссылки, поля, маркеры и кадры. Однотипные ветви проверялись на примерах. Представители выбирались по внутренним ссылкам и типу страницы. Важные для выбора разделы получили повторное внимание. Не проводились отправка форм, вход в кабинеты или имитация реального обращения.'),('p','Оценки по 14 критериям вычислены по признакам карточки. Данные из калькуляторов имеют смысл только при исходных параметрах. Редкость обозначает необычный ход в ручной подборке. Об отсутствии опыта агентства судить по доступным материалам нельзя.'),('p','Состояние проверки по каждому адресу, повторные попытки, фрагменты и причины неполноты доступны в папках 14_Database, 15_Methodology и 16_Progress. Во избежание повторного чтения сначала сверяйте нормализованный адрес и ID страницы.')])
export(10,'Аналитический отчёт STRUCTURA','Полный_аналитический_отчёт',chap)

