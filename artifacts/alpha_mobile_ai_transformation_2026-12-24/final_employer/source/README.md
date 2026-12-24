# Финальная презентация для работодателя

## Файлы
- `deck.pptx` — редактируемая версия, 15 слайдов.
- `deck.pdf` — версия для просмотра/отправки, 15 страниц. На последнем слайде есть видимые и кликабельные ссылки.
- `preview/contact_sheet.png` — контактный лист всех 15 страниц.
- `assets/dashboard.png`, `assets/calculator.png` — снимки существующих локальных интерфейсов.
- `source/build_deck.py` — исходник сборки; `source/notes.md` — источники и ограничения.

## Ресурсы на последнем слайде
GitHub (private), документация, демонстрационные материалы, Dashboard (HTML), Calculator (HTML), Jupyter Notebooks и GitHub Actions. Dashboard/Calculator — файлы проекта для локального просмотра, не публично размещённый веб-сервис.

## Пересборка
Из корня репозитория (нужны Python с `python-pptx` и Microsoft PowerPoint):
```bash
python3 artifacts/alpha_mobile_ai_transformation_2026-12-24/final_employer/source/build_deck.py
osascript artifacts/alpha_mobile_ai_transformation_2026-12-24/final_employer/source/export_pdf.applescript "$PWD"
```
На текущем хосте PowerPoint Automation возвращает `-9074`; для текущей PDF-версии сохранён проверенный 15-страничный рендер, а ссылки на последнем слайде добавлены как видимый текст и PDF URL-аннотации. При следующем PowerPoint-экспорте проверьте все 7 ссылок и номер страниц.

## Ограничения
Девять направлений — демонстрационные сценарии; S2 Marketing Performance Manager не добавлен как дополнительная экономия к V2. Модельные показатели не являются результатом внедрения у работодателя; цель −20% не подтверждена.
