# Лабораторные работы

Репозиторий: https://github.com/abakarovy/delete2

![Lint & Static Analysis](https://github.com/abakarovy/delete2/actions/workflows/lint.yml/badge.svg)

## Lab 7. Статический анализ и линтеры

Папка: `lab7-lint/`

- исправлен `src/legacy_module.py`
- baseline и итоговые выводы в `reports/`
- отчёт: `lab7-lint/REPORT.md`

```bash
cd lab7-lint
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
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
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.cli --weight 2.5 --distance 15 --express
mkdocs serve
```
