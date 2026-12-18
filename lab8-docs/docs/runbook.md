# Runbook

Версия документа: 1.0  
Дата: 2026-12-18

## Установка

Нужен Python 3.10 или новее.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Настройка

Тарифы лежат в `configs/default.yaml`.

Обязательные секции: `tariffs` и `limits`. Секция `logging` необязательная. Если её нет, лог пишется в `delivery.log` с уровнем `INFO`.

После правки YAML программу перезапускать отдельно не нужно: конфиг читается при каждом запуске.

## Проверка, что всё живо

```bash
pytest
python -m src.cli --weight 2.5 --distance 15 --express
```

Ожидается `Стоимость: 520.00 ₽` и код возврата 0.

## Типовые инциденты

| Симптом | Причина | Что сделать |
|---|---|---|
| `Config file not found` | Неверный `--config` или запуск не из корня проекта | Проверить путь к YAML |
| `Missing required section` | В YAML нет `tariffs` или `limits` | Вернуть секцию из `configs/default.yaml` |
| `weight must be in 0.1..50` | Вес вне диапазона | Исправить `--weight` |
| `distance must be in 1..1000` | Расстояние вне диапазона | Исправить `--distance` |
| Нет файла `delivery.log` | Нет права на запись в текущую папку | Запускать из папки, куда можно писать |

## Откат

Если после правки тарифов цена стала неверной, вернуть файл `configs/default.yaml` из git или из резервной копии и снова выполнить проверочный запуск на 520.00 ₽.
