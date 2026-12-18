# Lint Lab: статический анализ и линтеры

![Lint & Static Analysis](https://github.com/abakarovy/delete2/actions/workflows/lint.yml/badge.svg)

Репозиторий: https://github.com/abakarovy/delete2

## Что внутри

- `src/legacy_module.py` — учебный модуль. Сначала в нём были ошибки, после лабораторной они исправлены.
- `tests/` — минимальные тесты поведения.
- `pyproject.toml` — конфигурация `ruff` и `mypy`.
- `.github/workflows/lint.yml` — CI с линтерами.
- `reports/` — baseline и итоговые выводы инструментов.
- `REPORT.md` — отчёт по лабораторной.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

ruff check .
ruff format --check .
mypy src
bandit -r src -ll
pytest -q
```

## Задание

См. методичку лабораторной «Статический анализ и линтеры».
