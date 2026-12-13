# Документированные компоненты и пределы проверки

Срез на 12.12.2026. Ссылки открываются через интернет. Для каждого технического варианта таблица solution_evidence.csv указывает, что именно подтверждает источник. Законодательные ссылки и лицензия используются для постановки вопросов. Редакцию, применимость, сроки и исключения требуется проверить перед внедрением. Возможности систем не означают наличие доступа у конкретного заказчика.

| ID | Документ | Применимость и граница |
|---|---|---|
| M01 | [Microsoft Power Query. Объединение](https://learn.microsoft.com/en-us/power-query/merge-queries-overview) | Соединение таблиц, в том числе поиск несовпавших строк. Выбор неверного ключа размножает операции. |
| M02 | [Microsoft Power Query. Добавление](https://learn.microsoft.com/en-us/power-query/append-queries) | Добавление строк нескольких наборов по именам столбцов. Согласовать типы и пропуски. |
| M03 | [pandas.merge](https://pandas.pydata.org/docs/reference/api/pandas.merge.html) | Контроль соотношения ключей, индикатор происхождения записи. Пустые ключи отбраковывать до соединения. |
| M04 | [PostgreSQL. Ограничения](https://www.postgresql.org/docs/current/ddl-constraints.html) | Первичный, уникальный и внешний ключ, проверки строки. Межстрочные денежные лимиты требуют отдельной транзакции. |
| M05 | [PostgreSQL. Доступ к строкам](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) | Политики видимости строк. Различать роли, владельца таблицы и привилегии обхода. |
| M06 | [Python decimal](https://docs.python.org/3/library/decimal.html) | Десятичные операции и правила округления. Точность и валюту определяет методика клиента. |
| M07 | [Google OR-Tools. Очередь операций](https://developers.google.com/optimization/scheduling/job_shop) | Очередность этапов и запрет пересечения на одном ресурсе. Нужны длительности и зависимости. |
| M08 | [Google OR-Tools. Расписание смен](https://developers.google.com/optimization/scheduling/employee_scheduling) | Назначение доступных исполнителей с ограничениями. Местные правила рабочего времени вводит работодатель. |
| M09 | [Google OR-Tools. Маршруты с интервалами](https://developers.google.com/optimization/routing/vrptw) | Выбор маршрутов с окнами прибытия. Требуется отдельная матрица времени в пути. |
| M10 | [n8n. Запуск по времени](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/) | Интервал или календарный запуск. Проверить часовой пояс и активацию процесса. |
| M11 | [n8n. Webhook](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/) | Приём входящего события. Дубли, пропуски и повторную доставку обрабатывает прикладная логика. |
| M12 | [n8n. Проверка человеком вызова инструмента](https://docs.n8n.io/advanced-ai/human-in-the-loop-tools/) | Приостановка до решения проверяющего. Не гарантирует правильность решения модели. |
| M13 | [1С. Стандартный интерфейс REST](https://v8.1c.ru/platforma/rest-interfeys/) | OData 3.0, метаданные и чтение объектов. Нужна публикация и права на выбранные объекты конкретной конфигурации. |
| M14 | [Битрикс24. crm.item.list](https://apidocs.bitrix24.ru/api-reference/crm/universal/crm-item-list.html) | Выборка доступных элементов CRM с фильтром. Проверить тип сущности, набор полей, версию и разрешения. |
| M15 | [amoCRM. Сделки](https://www.amocrm.ru/developers/content/crm_platform/leads-api) | Список сделок и параметры выборки. Проверить доступ интеграции и пользовательские поля. |
| M16 | [Wildberries. Документы и бухгалтерия](https://dev.wildberries.ru/docs/openapi/documents-and-accounting) | Список и детализация отчётов реализации. Сопоставить редакцию схемы, периоды и возвраты. |
| M17 | [Яндекс Маркет. Отчёт по стоимости услуг](https://yandex.ru/dev/market/partner-api/doc/ru/reference/reports/generateUnitedMarketplaceServicesReport) | Запрос отчёта о расходах продавца. Не распространять набор полей на другие площадки. |
| M18 | [Wildberries. Методы финансового API](https://dev.wildberries.ru/knowledge-base/articles/01a1b6ff-85d0-706d-84bd-483b36849b3e) | Ограничения типа токена и методов. Право доступа продавца проверять до проектирования обмена. |
| A01 | [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) | Распознавание печатного текста на изображениях. Координаты и качество зависят от подготовки и языкового пакета. |
| A02 | [OpenAI Whisper](https://github.com/openai/whisper) | Распознавание и временная разметка речи. Возможны вставки и ошибки имён, роли говорящих отдельно не подтверждаются. |
| A03 | [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | Разбор структуры документов и таблиц. Проверить конкретные макеты, языки и версию модели. |
| A04 | [Sentence Transformers. Поиск по смыслу](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html) | Кандидаты по близости представлений запроса и документов. Близость не равна тождеству. |
| A05 | [pgvector](https://github.com/pgvector/pgvector) | Хранение и поиск векторов PostgreSQL. Приближённый индекс может пропустить нужный фрагмент. |
| A06 | [Ollama. Структурированные ответы](https://docs.ollama.com/capabilities/structured-outputs) | Задание схемы полей результата для локального запуска. Схема не гарантирует истинность содержания. |
| A07 | [scikit-learn. TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) | Разделение по времени без обучения на будущих датах. Согласовать равные интервалы и разрыв валидации. |
| A08 | [scikit-learn. Выбросы](https://scikit-learn.org/stable/modules/outlier_detection.html) | Выделение необычных наблюдений. Сигнал требует разбора, вывод о нарушении не допускается. |
| A09 | [scikit-learn. Признаки прошлых периодов](https://scikit-learn.org/stable/auto_examples/applications/plot_time_series_lagged_features.html) | Пример прогноза ряда, отложенной проверки и оценки неопределённости. Точность на ином наборе неизвестна. |
| A10 | [OpenCV. Обработка изображений](https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html) | Фильтрация и подготовка кадра. Отдельно настраиваются свет, масштаб и положение изделия. |
| A11 | [Anomalib](https://github.com/open-edge-platform/anomalib) | Модели визуальных отклонений на промышленных кадрах. Для конкретного дефекта требуется свой испытательный набор. |
| A12 | [Ollama. Вызов инструментов](https://docs.ollama.com/capabilities/tool-calling) | Модель может предложить вызов функции, проверка полномочий и исполнение остаются в коде. |
| A13 | [Metabase. Оповещения](https://www.metabase.com/docs/latest/questions/alerts) | Оповещение по результату запроса. Проверить тип вопроса, уведомления и доступ получателей. |
| A14 | [PostgreSQL. Оконные функции](https://www.postgresql.org/docs/current/tutorial-window.html) | Сравнение внутри группы и накопительный итог. Указать порядок событий и границы окна. |
| A15 | [Grafana Alerting](https://grafana.com/docs/grafana/latest/alerting/) | Правила по временным рядам и уведомления. Проверить, что отсутствие сигнала не считается штатным значением. |
| A16 | [Odoo 18. Партии](https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/product_management/product_tracking/lots.html) | Пример отслеживания партий в складских операциях. Нужны сохранённые идентификаторы партии. |
| A17 | [Odoo 18. Правила пополнения](https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/replenishment/reordering_rules.html) | Пример параметров минимума, максимума и кратности пополнения. Фактические сроки поставщика задаются отдельно. |
| A18 | [Odoo 18. Контроль оплаты](https://www.odoo.com/documentation/18.0/applications/finance/accounting/payments/follow_up.html) | Пример работы с неоплаченными счетами и сроками. Оплаты и споры требуют сверки. |
| T01 | [LangGraph. Прерывания](https://docs.langchain.com/oss/python/langgraph/interrupts) | Приостановка и возобновление цепочки с сохранённым состоянием. При повторе шага нужна защита от дублей. |
| T02 | [Camunda 8. Задачи человека](https://docs.camunda.io/docs/components/modeler/bpmn/user-tasks/) | Поручения, исполнитель и завершение задачи в процессе. Не подтверждает физическое исполнение. |
| T03 | [Camunda 8. Таймеры](https://docs.camunda.io/docs/components/modeler/bpmn/timer-events/) | Таймеры ожидания и эскалации. Проверить календарь и допустимую задержку обработки. |
| T04 | [n8n. Ожидание](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.wait/) | Пауза до события или срока. Требуются срок действия и проверка источника подтверждения. |
| T05 | [Nextcloud. Версии WebDAV](https://docs.nextcloud.com/server/stable/developer_manual/client_apis/WebDAV/versions.html) | Перечень версий файла. Полнота архива зависит от настроек хранения. |
| T06 | [n8n. Извлечение из файла](https://github.com/n8n-io/n8n-docs/blob/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.extractfromfile.md) | Обработка табличных выгрузок CSV и XLSX. Нужен контроль заголовков и типов. |
| T07 | [QGIS. Сетевой анализ](https://docs.qgis.org/3.10/en/docs/user_manual/processing_algs/qgis/networkanalysis.html) | Пример расчёта зон доступности по сети. Историческая документация, проверить версию и актуальность дорог. |
| L01 | [Россия. 152-ФЗ, статья 18](https://www.consultant.ru/document/cons_doc_LAW_61801/cbf4e15b7c330f9372e876cdf2bc928bad7950ef/) | Проверить условия сбора и места обработки персональных данных граждан РФ, применимость исключений. |
| L02 | [Казахстан. Закон о персональных данных](https://www.gov.kz/org/telecom/documents/details/175?lang=ru) | Правительственная публикация. Проверить актуальные условия трансграничной передачи по статье 16. |
| L03 | [Беларусь. 99-З, статья 9](https://service.securitm.ru/docs/zakon-rb-99-3/statia-9) | Справочная копия. Проверить уровень защиты в стране получателя и допустимое основание передачи по действующей редакции. |
| L04 | [n8n. Условия лицензии](https://docs.n8n.io/sustainable-use-license/) | Различать внутреннее использование, консалтинг и предоставление сервиса другим лицам. Перед тиражированием уточнить лицензию. |
| L05 | [Россия. 152-ФЗ, статья 12](https://www.consultant.ru/document/cons_doc_LAW_61801/e4ebbe1780de623c7cf32a59ca82a7bb523a25dd/) | Проверить процедуру трансграничной передачи, основания и уведомление до подключения внешнего сервиса. |
| L06 | [Казахстан. Хранение, статья 12](https://adilet.kz/ru/laws/doc-72730/st-12/) | Справочная копия. Проверить размещение базы хранения в Казахстане и редакцию закона. |

