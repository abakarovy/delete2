# Матрица трассировки

| ID | Требование | Модуль | Документ | Тест | Статус |
|---|---|---|---|---|---|
| R1 | Вес должен быть от 0.1 до 50 кг | `delivery.py::validate` | user-guide, параметры | `test_validate_weight_too_small` | ок |
| R2 | Расстояние должно быть от 1 до 1000 км | `delivery.py::validate` | user-guide, параметры | `test_validate_distance_too_big` | ок |
| R3 | Логическое значение вместо числа отвергается | `delivery.py::validate` | architecture, правила | `test_validate_rejects_bool` | ок |
| R4 | До 1 кг базовая цена 200 ₽ | `delivery.py::base_cost` | architecture, правила | `test_base_cost_min_weight` | ок |
| R5 | Каждый начатый кг сверх 1 кг стоит 50 ₽ | `delivery.py::base_cost` | architecture, правила | `test_base_cost_2_1_kg` | ок |
| R6 | Первые 10 км входят в цену | `delivery.py::distance_cost` | architecture, правила | `test_distance_cost_within_included` | ок |
| R7 | Каждый начатый км сверх 10 км стоит 20 ₽ | `delivery.py::distance_cost` | architecture, правила | `test_distance_cost_15_5_km` | ок |
| R8 | Экспресс добавляет 30% | `delivery.py::calculate` | user-guide, примеры | `test_calculate_express` | ок |
| R9 | Страховка добавляет 5% | `delivery.py::calculate` | user-guide, примеры | `test_calculate_insurance` | ок |
| R10 | Экспресс и страховка вместе дают +35% | `delivery.py::calculate` | architecture, правила | `test_calculate_both_markups_additive` | ок |
| R11 | При ошибке ввода CLI возвращает 1 | `cli.py::main` | user-guide, коды возврата | ручной запуск `--weight 0.05` | ок |
| R12 | При ошибке конфига CLI возвращает 2 | `cli.py::main` | runbook, инциденты | ручной запуск `--config missing.yaml` | ок |
| R13 | Конфиг обязан содержать `tariffs` и `limits` | `config.py::load_config` | runbook, настройка | нет отдельного теста | частично |
| R14 | Лог пишется в файл и stderr | `logger.py::setup_logger` | ADR-003 | нет отдельного теста | частично |

Для каждого публичного модуля есть документ: `cli.py` описан в руководстве пользователя и API, `delivery.py` — в архитектуре, `config.py` — в runbook, `logger.py` — в ADR-003.
