import os,csv,json,zipfile,collections,io,sys,hashlib,re
from pathlib import Path
src=Path('C:/Users/ruisk/Downloads')
out=Path('STRUCTURA_Концепция')
cache=Path('_structura_review')
d=json.loads(Path('STRUCTURA_Решение/Каталог.json').read_text(encoding="utf-8"))
i=d['inds']
rows=d['rows']
def load(x):return json.loads((cache/(str(x)+'.json')).read_text(encoding='utf-8-sig'))

import math
raw=[
[(6,4,41,0),(5,2,13,0),(6,1,15,0),(9,2,16,1),(5,0,18,1),(7,3,8,0)],
[(6,1,22,0),(6,2,10,0),(10,4,13,0),(6,4,5,0),(8,8,1,1),(5,2,9,0)],
[(3,2,None,None),(4,1,None,None),(3,2,None,None),(2,0,None,None),(3,1,None,None),(3,2,None,None)]]
industries=['Производство','Логистика','Стоматологии'];routes=['/manufacturing','/logistics','/clinics']
S=[[sum(r[k] for r in q) for k in (0,1)]for q in raw]
A=[[sum(sector[l][k]for sector in raw) for k in (0,1)]for l in range(6)]
print(S,A)
assert S==[[38,12],[41,21],[18,8]] and [sum(z[k]for z in S)for k in (0,1)]==[97,41]
def pct(n):return (f'{100*n:.1f}').replace('.',',')+'%'
def band(n,k):
 z=1.95996398454;p=k/n;cent=(p+z*z/(2*n))/(1+z*z/n);w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
 return pct(max(0,cent-w))+' – '+pct(min(1,cent+w))
def cell(n,k):return f'<td><b>{k} / {n}</b><span>{pct(k/n)}</span></td>'
tr=''
for x,(n,k) in enumerate(A):
 tr+=f'<tr><th>lend-{x+1}</th>'+''.join(cell(*s[x][:2])for s in raw)+cell(n,k)+'</tr>'
tr+='<tr><th>Итого</th>'+''.join(cell(*s)for s in S)+cell(97,41)+'</tr>'
unc=''.join(f'<tr><th>lend-{l+1}</th>'+''.join('<td>'+band(*s[l][:2])+'</td>'for s in raw)+'</tr>' for l in range(6))
with (out/'Метрика_18_строк.csv').open('w',encoding='utf-8-sig',newline='')as f:
 cw=csv.writer(f,delimiter=';');cw.writerow(['Счётчик','Начало','Конец','Источник','Отрасль','Путь','Вариант','Визиты','Отказы','Доля отказов','Среднее время, сек','calculator_use по отчёту','Заявки','95% интервал Уилсона для доли отказов'])
 for y,s in enumerate(raw):
  for l,(v,k,t,u)in enumerate(s):
   cw.writerow(['114809188','04.12.2026','09.12.2026','Яндекс Директ',industries[y],routes[y],f'lend-{l+1}',v,k,pct(k/v),t if t!=None else 'нет данных',u if u!=None else 'нет данных',0,band(v,k)])
print(band(5,0),band(6,1),band(9,2))

events=[('task_view','Открылась задача с известным кодом. Просмотр страницы регистрируется отдельно от действий.'),('calc_edit','Посетитель сам изменил значение. Автозаполнение исходного примера не учитывается.'),('calc_result','После действия человека проверены поля, получен новый результат и пользователь видит его на экране. Для доли визитов с расчётом каждый визит учитывается один раз.'),('demo_complete','В примере посетитель разобрал спорную ситуацию и увидел итог.'),('form_start','Первое осмысленное действие в форме. Открытие окна считаем отдельно.'),('lead_success','Обращение принято сервером и сохранено. Повторная отправка с тем же идентификатором не создаёт вторую заявку.'),('lead_qualified','Внутри CRM менеджер подтвердил соответствие целевому сегменту и наличие задачи.')]
s=(cache/'report8.txt').read_text(encoding="utf-8").replace('@@TR@@',tr).replace('@@UNC@@',unc).replace('@@EVENT@@',''.join('<tr><th><code>'+k+'</code></th><td style="text-align:left">'+f+'</td></tr>'for k,f in events))
assert '@@'not in s
(out/'Разбор_Метрики.html').write_text(s,encoding="utf-8")
(out/'Начать.txt').write_text("""СТРУКТУРА  /  Рабочая концепция  /  12 декабря 2026 года

Распакуйте архив. Откройте «Структура.html» двойным щелчком.

• Стартовый пример показывает, как мог бы выглядеть переход по объявлению для производства. Поменяйте значения в калькуляторе, нажмите «Разобрать пример» и уточните недостающий размер.
• Для сравнения выберите логистику или стоматологии. На телефоне переключение находится в «Все 32 отрасли».
• Нажмите на логотип «Структура», чтобы увидеть общую главную страницу с поиском по задаче и выбором отрасли.
• Кнопка «Обсудить задачу» открывает черновик. Сохранение файла работает локально. Отправки контактов и аналитики нет.
• «Разбор_Метрики.html» содержит расчёты по всем шести вариантам, ссылки на три примера и план проверки целей. В «Метрика_18_строк.csv» сохранены исходные числа пользователя и расчёт долей отказов.

Примеры в прототипе условные. Для постоянной работы в сети потребуются редактура, проверка цен и формул, подключение сайта к CRM и настройка аналитики.
""",encoding="utf-8-sig")
print('reports',[(x.name,x.stat().st_size) for x in out.iterdir()])
