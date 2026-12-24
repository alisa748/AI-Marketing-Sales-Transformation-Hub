# Финальная презентация для работодателя

## Файлы
- `deck.pptx` — редактируемая версия, 15 слайдов.
- `deck.pdf` — версия для просмотра/отправки, 15 страниц. На последнем слайде указан private GitHub URL; PDF-ссылка видимая и кликабельная.
- `preview/contact_sheet.png` — обновлённый контактный лист всех 15 страниц.
- `assets/dashboard.png`, `assets/calculator.png` — снимки существующих локальных интерфейсов.
- `source/build_deck.py` — исходник сборки презентации.
- `source/notes.md` — карта слайдов, источников и ограничений.

## Пересборка
Из корня репозитория (нужны Python с `python-pptx` и Microsoft PowerPoint для полного экспорта):
```bash
python3 artifacts/alpha_mobile_ai_transformation_2026-12-24/final_employer/source/build_deck.py
osascript artifacts/alpha_mobile_ai_transformation_2026-12-24/final_employer/source/export_pdf.applescript "$PWD"
```
На текущем хосте PowerPoint Automation вернул ошибку `-9074`; поэтому для текущей проверенной PDF-версии последний URL добавлен как видимый текст и кликабельная PDF-аннотация. При повторном экспорте обязательно сверять 15 страниц и ссылку на последнем слайде.

## Контроль содержания
- Включены девять демонстрационных направлений, включая отдельный S2 AI Marketing Performance Manager.
- S2 не добавляется как дополнительная экономия к V2-портфелю.
- Модельные показатели не выдаются за фактический эффект Альфа-Мобайл; цель −20% не подтверждена.
- Скриншоты интерфейсов относятся к локальному демо, а не к системам работодателя.
- GitHub: https://github.com/alisa748/AI-Marketing-Sales-Transformation-Hub (private).
