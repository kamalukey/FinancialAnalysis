import math

import pytest

from financial_analysis import (
    compound_amount,
    compound_interest,
    continuous_compound_amount,
    effective_annual_rate,
    simple_interest,
    simple_interest_amount,
    years_to_reach,
)


def test_simple_interest():
    assert simple_interest(10_000, 5, 3) == pytest.approx(1_500)
    assert simple_interest_amount(10_000, 5, 3) == pytest.approx(11_500)


def test_simple_interest_zero_rate():
    assert simple_interest(10_000, 0, 5) == 0


def test_compound_annual():
    # 10,000 at 10% compounded yearly for 2 years = 12,100
    assert compound_amount(10_000, 10, 2, compounds_per_year=1) == pytest.approx(12_100)
    assert compound_interest(10_000, 10, 2, compounds_per_year=1) == pytest.approx(2_100)


def test_compound_quarterly():
    # 1,00,000 at 8% quarterly for 5 years: 100000 * 1.02^20
    assert compound_amount(100_000, 8, 5, compounds_per_year=4) == pytest.approx(148_594.74, abs=0.01)


def test_continuous():
    assert continuous_compound_amount(1_000, 5, 10) == pytest.approx(1_000 * math.e**0.5)


def test_effective_annual_rate():
    assert effective_annual_rate(12, 12) == pytest.approx(12.6825, abs=1e-4)


def test_years_to_reach_doubling():
    # Doubling at 10% compounded yearly takes ~7.27 years
    assert years_to_reach(1_000, 2_000, 10, compounds_per_year=1) == pytest.approx(7.2725, abs=1e-4)


@pytest.mark.parametrize(
    "args",
    [(-1, 5, 1), (100, -5, 1), (100, 5, -1), (float("nan"), 5, 1)],
)
def test_invalid_inputs(args):
    with pytest.raises(ValueError):
        simple_interest(*args)


def test_invalid_compounding():
    with pytest.raises(ValueError):
        compound_amount(100, 5, 1, compounds_per_year=0)
