"""Минимальные тесты поведения модуля."""

import pytest

from src.legacy_module import calculate_discount, compute_hash, process


def test_calculate_discount_basic():
    assert calculate_discount(100, 10) == pytest.approx(90.0)


def test_calculate_discount_none_price():
    assert calculate_discount(None) == 0


def test_compute_hash_str():
    # MD5 заменён на SHA-256, поэтому ожидаемый хеш тоже обновлён.
    assert (
        compute_hash("abc")
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )


def test_process_empty():
    assert process([]) == []
