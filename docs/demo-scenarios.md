# Демонстрационные сценарии: реестр 9 кейсов

Сценарии ниже собраны из уже существующих артефактов проекта. Один набор — проектная диагностика, другой — финансовая модель; они не складываются и не подтверждают причинный эффект.

| № | Сценарий | Готовые артефакты | Что демонстрирует | Статус / ограничение |
|---|---|---|---|---|
| 1 | Marketing Spend Optimization | datasets/financial_model_v2/, cost ledger, Economics MCP snapshots, HTML Dashboard/Calculator | Уникальный 90-дневный бюджет, AS IS/TO BE, сценарии сокращения расходов | Финансовая модель; цель −20% не достигнута |
| 2 | Marketing Intelligence | reports/scenarios_v2/S1_*; reports/analytics/S1_*; competitor/tariff/feedback/MNP summaries | Сегменты, предложения, барьеры и план проверки офферов | Проектные срезы; источник/причинность проверяются отдельно |
| 3 | Sales & Conversion Intelligence | artifacts/alpha_mobile_ai_transformation_2026-12-24/examples/sales_conversion/; reports/scenarios_v2/S3_* | Агрегированная воронка, MNP completion, этапы потерь и приоритеты анализа | Не CRM-результат; cohort maturity и допустимость контакта требуют проверки |
| 4 | AI Content Factory | examples/campaign_mnp/: copy deck, storyboard, landing draft, SVG assets, A/B plan | Согласуемый пакет материалов при человеческом review | Черновики; публикации не было |
| 5 | Customer Growth & Monetization | datasets/financial_model_v2/customer_monetization.csv; examples/customer_growth/ | Раздельные когорты retention, upsell, cross-sell, reactivation | Модельные вклады уже включены в V2; повторно не прибавлять |
| 6 | Customer Retention | examples/retention/communications_playbook.md | Сервисные сигналы, suppression и безопасную эскалацию | Допущение churn 9%→7% не наблюдалось; отсутствие отзыва не равно оттоку |
| 7 | AI Campaign Manager / Multi-Agent Campaign | examples/campaign_mnp/; S1 campaign material; approval checklist | Бриф → план → черновые материалы → A/B → human gate | Плановая кампания не запускалась; бюджет не утверждался |
| 8 | Data & Process Modeling | examples/process/; notebooks/public/reproducible_process_analysis.ipynb; docs/90-day-roadmap.md | AS IS/TO BE, задачи, часы, контрольные точки и процессные сценарии | Модельный процессный эффект; часы не равны экономии ФОТ |
| 9 | AI Marketing Performance Manager | reports/scenarios_v2/S2_*; notebooks/public/v2/02_marketing_performance.ipynb | Диагностику каналов, CAC/CPL, бюджета, воронки и эффективности | Отдельный проектный анализ; не равен cash savings −20% и не прибавляется к сценарию №1 |

## Три кейса для работодателя

### AI Campaign Manager
Показать существующий MNP-пакет: бриф, проверка фактов, сегмент/канал, медиаплан, тексты, визуальные варианты, черновик лендинга, эксперимент и checklist согласования. Агент готовит материалы, человек решает, публиковать ли их и запускать ли кампанию.

### AI Marketing Performance Manager
Показать существующие S2-отчёты и notebook: изменение каналовых KPI, spend/funnel, диагностические проверки и возможный эксперимент. Отделить рост эффективности на рубль от сокращения абсолютных денежных расходов. Портфельная модель V2 — другой расчётный слой и не складывается с S2.

### AI Customer Conversion Manager
Показать существующие S3-агрегаты: лиды → контакт → квалификация → заявка → активация; отдельно MNP completion. Проблемы и причины — гипотезы до проверки когортой и контрольным тестом. Любая CRM-коммуникация требует consent/eligibility gate и отдельного согласования.

## Правила интерпретации

- Финансовые, когортные и процессные значения не являются результатом внедрения в Альфа-Мобайл.
- Время, выручка и вклад показываются отдельно от денежного сокращения расходов.
- S2 performance diagnosis и V2 portfolio economics — разные аналитические результаты; их эффекты не суммируются.
- Не выполнять публикацию, рассылку, изменение бюджета/CRM или работу с персональными данными без явного решения уполномоченного владельца.
