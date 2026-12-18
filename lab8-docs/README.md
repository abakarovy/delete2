# delivery-cli

Консольная утилита считает стоимость доставки по весу, расстоянию и двум флагам: экспресс и страховка.

Код лабораторной не менялся. Эта папка — комплект документации к готовой программе.

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m src.cli --weight 2.5 --distance 15 --express
# Стоимость: 520.00 ₽
```

## Документы

- [Архитектура](docs/architecture.md)
- [Руководство пользователя](docs/user-guide.md)
- [Runbook](docs/runbook.md)
- [CLI как API](docs/api.md)
- [ADR-001: YAML для конфига](docs/adr/001-yaml-config.md)
- [ADR-002: коды возврата](docs/adr/002-exit-codes.md)
- [ADR-003: логирование](docs/adr/003-logging.md)
- [CHANGELOG](CHANGELOG.md)
- [Как править документацию](CONTRIBUTING.md)
- [Отчёт по лабораторной](REPORT.md)

## Тесты

```bash
pytest
```

## Сайт документации

```bash
mkdocs serve
mkdocs build
```
