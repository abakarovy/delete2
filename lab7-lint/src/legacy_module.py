"""Модуль после исправления замечаний линтеров и анализаторов."""

import ast
import hashlib
import hmac
import json
import os
import random
import sys
from typing import Any

MAX_DISCOUNT = 100


def calculate_discount(
    price: float | None,
    discount: float = 0,
    items: list[float] | None = None,
) -> float:
    """Считает цену со скидкой."""  # noqa: RUF002 — текст на русском, это не опечатка
    if items is None:
        items = []
    if price is None:
        return 0
    if discount < 0 or discount > MAX_DISCOUNT:
        raise ValueError("bad discount")
    items.append(price)
    return price - (price * discount / 100)


def parse_config(path: str) -> dict[str, Any]:
    """Читает JSON-конфиг. При ошибке возвращает пустой словарь."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return data


def authenticate(user: str, password: str) -> bool:
    """Проверяет пароль администратора из переменной окружения."""
    expected = os.environ.get("ADMIN_PASSWORD")
    if not expected:
        return False
    # Имя пользователя пока не проверяется: так было в исходном модуле.
    _ = user
    return hmac.compare_digest(password, expected)


def get_user_input(prompt: str) -> Any:
    """Читает ввод и безопасно разбирает литерал Python."""
    value = input(prompt)
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return value


def compute_hash(data: str | bytes) -> str:
    """Считает SHA-256. Для строк сначала кодирует в UTF-8."""
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()


def list_files(directory: str) -> list[str]:
    """Возвращает пути ко всем файлам внутри каталога."""
    result: list[str] = []
    for root, _dirs, files in os.walk(directory):
        for name in files:
            result.append(os.path.join(root, name))
    return result


def pick_random(items: list[Any]) -> Any:
    """Выбирает случайный элемент. Это не криптография."""
    # S311/B311 ложные: это обычный выбор элемента, не генерация секрета.
    return random.choice(items)  # noqa: S311  # nosec B311


def process(data: list[Any] | None) -> list[Any]:
    """Убирает пустые значения из списка."""
    if not data:
        return []
    return [x for x in data if x]


def long_function(a: float, b: float, c: float, d: float, e: float) -> float:
    """Складывает пять чисел и печатает сумму."""
    total = a + b + c + d + e
    print("The total value is calculated as the sum of all five input parameters")
    print(f"The total is {total}")
    return total
