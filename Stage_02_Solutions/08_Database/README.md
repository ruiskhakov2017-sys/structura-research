# Машиночитаемые результаты

Идентификаторы строковые. CSV с BOM и разделителем-запятой, многострочные поля экранированы. Используйте чтение в UTF-8-sig и CSV-парсер. Не разбивайте файл вручную по строкам.

* mechanisms.csv хранит 148 механизмов, original_problems.csv — 208 проявлений. Каждая строка второго файла сохраняет все поля problem_manifestations, значения классификатора, общую проблему, economics и original_card в JSON. Исходные денежные записи есть также в problem_economics.csv. В stage1 находятся побайтовые копии всех 18 исходных CSV.
* solutions.csv и одноимённая таблица SQLite содержат технические записи S и V, а также заключения O. Для технического счёта используйте decision_only=0 или представление technical_variants. Основные ответы, включая O, собраны в primary_cases. Связь идёт от problem_id к manifestation_id и далее к solution_id. В problem_solution_mapping сохраняются все 264 связи. В alternative_solutions указано, с чем сравнить каждый из 56 вариантов.
* solutions.jsonl даёт объект на строку. Ключи id, mid, pid соответствуют решению, проявлению и проблеме. details содержит 82 поля на русском языке. sources указывает на свидетельства первого этапа, refs на документацию, org обозначает отсутствие техрешения, main выделяет основной разбор. В originalMechanism содержится отдельный неизменённый текст общей проблемы. HTML хранит тот же массив в script#dataset.
* case_sources, sources, problem_scores и hypotheses_checks хранят исходные связи и отдельный контроль гипотез. solution_evidence связывает варианты с technical_sources. Документы по условиям доступа и размещения дополняют связи на уровне методики.
* base_solutions и reusable_components дают 65 групп и общие функции. universal_solutions содержит все группы с несколькими кодами отраслей. Для отбора по переносимости применяйте колонку category. complex_products связывается через product_mapping.
* questions_15, review_14, unresolved_problems и summary дают контроль и агрегаты. Расшифровка q01 и следующих полей находится в [методике](../11_Methodology/Method.md). Признак is_ai соответствует классам 3–5. agent входит в is_ai. analytics может пересекаться с обеими технологиями.

## Примеры запросов только для чтения

~~~sql
SELECT feasibility, count(*) AS variants, count(DISTINCT problem_id) AS problems
FROM technical_variants GROUP BY feasibility;

SELECT p.problem_id, p.problem FROM mechanisms p
WHERE NOT EXISTS (SELECT 1 FROM technical_variants s WHERE s.problem_id=p.problem_id);

SELECT s.solution_id, o.title, s."Понятное название решения", s.test
FROM technical_variants s JOIN original_problems o USING(manifestation_id)
WHERE s.agent=1 ORDER BY s.solution_id;
~~~

После уточнения условий добавляйте отдельную версию или таблицу решений. Исходные строки, уровни и личные заметки не перезаписывать.
