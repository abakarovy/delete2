# Отчёт. Лабораторная работа «Статический анализ и линтеры»

**Студент:** george  
**Система:** учебный модуль `src/legacy_module.py`  
**Репозиторий:** https://github.com/abakarovy/delete2

## 1. Baseline

До исправлений код специально содержал ошибки. Тесты при этом проходили: `4 passed`. Значит, тесты ловят не все проблемы.

| Инструмент | Что показал до правок |
|---|---|
| ruff check | 21 замечание |
| ruff format --check | 4 файла нужно переформатировать |
| mypy src | ошибок нет |
| bandit -r src -ll | 1 Medium (`eval`) и 1 High (MD5). Ещё 2 Low bandit в этот режим не выводит |

У ruff больше всего стилевых замечаний: нет перевода строки в конце файла, неотсортированные импорты, лишние присваивания. Рядом с ними есть настоящие баги и дыры в безопасности: мутабельный аргумент по умолчанию, голый `except`, `eval`, пароль в коде, MD5.

Полные выводы лежат в `reports/ruff-baseline.txt`, `reports/mypy-baseline.txt`, `reports/bandit-baseline.txt`.

## 2. Классификация проблем

| № | Файл:строка | Инструмент | Правило | Описание | Категория | Решение |
|---|---|---|---|---|---|---|
| 1 | legacy_module.py:7 | ruff | F401 | Импорт `sys` не используется | стиль | исправить |
| 2 | legacy_module.py:11 | ruff | F401 | Импорт `Optional` не используется | стиль | исправить |
| 3 | legacy_module.py:6 | ruff | I001 | Импорты стоят не по порядку | стиль | исправить |
| 4 | legacy_module.py:14 | ruff | S105 | Пароль записан прямо в коде | безопасность | исправить |
| 5 | legacy_module.py:17 | ruff | B006 | Мутабельный аргумент `items=[]` | баг | исправить |
| 6 | legacy_module.py:19 | ruff | E711 | Сравнение `price == None` | стиль | исправить |
| 7 | legacy_module.py:25 | ruff | RET504 | Лишнее присваивание перед `return` | стиль | исправить |
| 8 | legacy_module.py:33 | ruff | E722 | Голый `except:` | баг | исправить |
| 9 | legacy_module.py:39 | ruff | SIM103 | Лишний `if` вместо прямого `return` | стиль | исправить |
| 10 | legacy_module.py:46 | ruff / bandit | S307 / B307 | `eval` выполняет любой ввод | безопасность | исправить |
| 11 | legacy_module.py:50 | ruff | E721 | Проверка типа через `type(x) == str` | стиль | исправить |
| 12 | legacy_module.py:52 | ruff / bandit | S324 / B324 | Слабый хеш MD5 | безопасность | исправить |
| 13 | legacy_module.py:57 | ruff | B007 | Переменная `dirs` в цикле не нужна | стиль | исправить |
| 14 | legacy_module.py:65 | ruff | S311 | `random.choice` помечен как небезопасный | ложное срабатывание | подавить |
| 15 | legacy_module.py:69 | ruff | SIM102 | Два вложенных `if` можно объединить | стиль | исправить |
| 16 | legacy_module.py:80 | ruff | F841 | Переменная `unused` нигде не читается | стиль | исправить |
| 17 | legacy_module.py:81 | ruff | W292 | Нет пустой строки в конце файла | стиль | исправить |
| 18 | legacy_module.py | mypy | — | До правок типы не проверялись строго, но явных ошибок mypy не нашёл | типы | добавить аннотации |

Категории: стиль, баг, типы, безопасность, ложное срабатывание.

## 3. Что исправлено

- Убраны неиспользуемые импорты `sys` и `Optional`.
- `eval` заменён на `ast.literal_eval`. Если строка не литерал, функция возвращает сам текст.
- Пароль больше не хранится в коде. `authenticate` читает `ADMIN_PASSWORD` из окружения и сравнивает через `hmac.compare_digest`.
- Голый `except:` заменён на `OSError` и `json.JSONDecodeError`.
- `== None` заменено на `is None`.
- `items=[]` заменено на `items=None`, список создаётся внутри функции.
- `type(data) == str` заменено на `isinstance`.
- MD5 заменён на SHA-256. Из-за этого обновлён тест `test_compute_hash_str`.
- У публичных функций появились type hints.
- Удалены `unused`, лишние промежуточные переменные и слишком длинная печать в `long_function`.
- Файл `tests/test_legacy_module.py.py` переименован в `tests/test_legacy_module.py`, иначе pytest не мог нормально импортировать тесты.

После исправлений проходят:

```bash
ruff check .
ruff format --check .
mypy src
bandit -r src -ll
pytest -q
```

Итог: ruff чистый, format чистый, mypy чистый, bandit без замечаний, 4 теста зелёные.

## 4. Diff для пяти ключевых мест

Пароль больше не лежит в исходнике:

```diff
-ADMIN_PASSWORD = "SuperSecret123"
+expected = os.environ.get("ADMIN_PASSWORD")
+return hmac.compare_digest(password, expected)
```

Опасный `eval` убран:

```diff
-    return eval(value)
+    try:
+        return ast.literal_eval(value)
+    except (ValueError, SyntaxError):
+        return value
```

Мутабельный аргумент больше не общий для всех вызовов:

```diff
-def calculate_discount(price, discount=0, items=[]):
+def calculate_discount(price, discount=0, items=None):
+    if items is None:
+        items = []
```

Голый `except` больше не глотает любые ошибки, включая остановку программы:

```diff
-        with open(path) as f:
-            data = json.load(f)
-        return data
-    except:
+        with open(path, encoding="utf-8") as f:
+            data = json.load(f)
+    except (OSError, json.JSONDecodeError):
         return {}
```

Слабый MD5 заменён:

```diff
-    return hashlib.md5(data).hexdigest()
+    return hashlib.sha256(data).hexdigest()
```

## 5. Настройка правил

В `pyproject.toml` к стартовому набору добавлены два семейства:

- `PL` — проверки pylint: сложность, magic values, подозрительные конструкции.
- `RUF` — собственные правила ruff.

`per-file-ignores`:

```toml
"tests/*" = ["S101"]
```

В тестах `assert` нужен pytest. Это не дыра в безопасности, поэтому правило S101 для папки `tests/` отключено.

Для `src/` включён строгий mypy:

```toml
[[tool.mypy.overrides]]
module = ["src", "src.*"]
strict = true
```

После этого пришлось явно прописать типы аргументов и возвращаемых значений. Строгий режим не отключался.

## 6. Подавленные предупреждения

1. `src/legacy_module.py`, `pick_random`: `# noqa: S311` и `# nosec B311`.  
   Почему ложное: функция выбирает случайный элемент списка. Она не делает пароль, токен или ключ. Если не подавить, ruff будет требовать `secrets` там, где криптография не нужна.

2. `src/__init__.py`, `src/legacy_module.py`, `tests/__init__.py`: `# noqa: RUF002`.  
   Почему ложное: правило думает, что русская «с» — это латинская `c`. В этом проекте docstring на русском, смешения алфавитов нет. Если не подавить, сборка красная только из-за языка комментариев.

## 7. CI

Workflow `.github/workflows/lint.yml` в корне репозитория запускает ruff, format, mypy, bandit и pytest для папки `lab7-lint`.

Репозиторий: https://github.com/abakarovy/delete2  
Прогоны: https://github.com/abakarovy/delete2/actions

Сначала пайплайн зелёный: [прогон #1](https://github.com/abakarovy/delete2/actions/runs/50376211670).

Потом в `src/legacy_module.py` специально добавлен неиспользуемый `import sys`. Сборка стала красной: [прогон #2](https://github.com/abakarovy/delete2/actions/runs/50376524392).

Импорт убран, сборка снова зелёная: [прогон #3](https://github.com/abakarovy/delete2/actions/runs/50378184626).

Скриншоты: `reports/ci-green-1.png`, `reports/ci-red.png`, `reports/ci-green-2.png`.

## 8. Выводы

Линтеры хорошо ловят стиль, неиспользуемый код, `eval`, слабый хеш и пароль в исходнике. Тесты этого не видели: до правок они были зелёные.

Тесты нужны для поведения. Например, они проверяют, что скидка 10% от 100 даёт 90. Линтер не знает, правильная ли формула.

Ложные срабатывания тоже бывают. `random.choice` для обычного выбора — не атака. RUF002 на русском тексте — тоже не ошибка программы. Такие места лучше подавлять точечно и писать рядом причину.

Самое полезное в работе: baseline. Без снимка «до» непонятно, что именно исправлено и сколько замечаний было сначала.
