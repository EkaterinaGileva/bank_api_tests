import pytest


def add_amount(balance: float, amount: float) -> float:
    return balance + amount


def sub_amount(balance: float, amount: float)-> float:
    return balance - amount


def get_credit_balance(amount: float) -> float:
    return -amount


def approx_balance(expected_balance: float):
    return pytest.approx(expected_balance, abs=0.001, rel=0)
