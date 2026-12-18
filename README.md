# Три работы

Сделано просто, под студенческую сдачу.

## Lab 7. Статический анализ и линтеры

Папка: `lab7-lint/`

- исправлен `src/legacy_module.py`
- baseline и итоговые выводы в `reports/`
- отчёт: `lab7-lint/REPORT.md`

```bash
cd lab7-lint
source .venv/bin/activate
ruff check .
ruff format --check .
mypy src
bandit -r src -ll
pytest -q
```

## Lab 8. Документирование ПО

Папка: `lab8-docs/`

Код delivery-cli не менялся, кроме `pythonpath` для pytest. Документация в `docs/`, отчёт в `REPORT.md`.

```bash
cd lab8-docs
source .venv/bin/activate
python -m src.cli --weight 2.5 --distance 15 --express
mkdocs serve
```

## ПЗ. Архитектура

Папка: `pz-architecture/`

Система та же, что в IDEF0: бронирование переговорных. Отчёт: `Отчет_архитектура_бронирование.docx`.

## GitHub

Публичные репозитории и скриншоты CI для lab 7 сейчас не выложены: токен GitHub на этом компьютере недействителен. После `gh auth login` можно запушить `lab7-lint` и `lab8-docs`.
