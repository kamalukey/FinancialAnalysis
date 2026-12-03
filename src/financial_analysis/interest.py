"""Simple and compound interest calculations.

All rates are annual percentages: pass 8.5 for 8.5% per year.
"""

from __future__ import annotations

import math

from ._validation import require_non_negative, require_positive, require_positive_int


def simple_interest(principal: float, annual_rate: float, years: float) -> float:
    """Interest earned with simple interest: P * r * t."""
    require_non_negative("principal", principal)
    require_non_negative("annual_rate", annual_rate)
    require_non_negative("years", years)
    return principal * (annual_rate / 100) * years


def simple_interest_amount(principal: float, annual_rate: float, years: float) -> float:
    """Principal plus simple interest."""
    return principal + simple_interest(principal, annual_rate, years)


def compound_amount(
    principal: float,
    annual_rate: float,
    years: float,
    compounds_per_year: int = 12,
) -> float:
    """Maturity value with compound interest: P * (1 + r/n) ** (n * t)."""
    require_non_negative("principal", principal)
    require_non_negative("annual_rate", annual_rate)
    require_non_negative("years", years)
    require_positive_int("compounds_per_year", compounds_per_year)
    rate_per_period = annual_rate / 100 / compounds_per_year
    return principal * (1 + rate_per_period) ** (compounds_per_year * years)


def compound_interest(
    principal: float,
    annual_rate: float,
    years: float,
    compounds_per_year: int = 12,
) -> float:
    """Interest earned with compound interest (maturity value minus principal)."""
    return compound_amount(principal, annual_rate, years, compounds_per_year) - principal


def continuous_compound_amount(principal: float, annual_rate: float, years: float) -> float:
    """Maturity value with continuous compounding: P * e ** (r * t)."""
    require_non_negative("principal", principal)
    require_non_negative("annual_rate", annual_rate)
    require_non_negative("years", years)
    return principal * math.exp(annual_rate / 100 * years)


def effective_annual_rate(annual_rate: float, compounds_per_year: int = 12) -> float:
    """Effective annual rate (as a percentage) for a nominal rate compounded n times a year."""
    require_non_negative("annual_rate", annual_rate)
    require_positive_int("compounds_per_year", compounds_per_year)
    return ((1 + annual_rate / 100 / compounds_per_year) ** compounds_per_year - 1) * 100


def years_to_reach(
    principal: float,
    target_amount: float,
    annual_rate: float,
    compounds_per_year: int = 12,
) -> float:
    """Years for `principal` to grow to `target_amount` with compound interest."""
    require_positive("principal", principal)
    require_positive("target_amount", target_amount)
    require_positive("annual_rate", annual_rate)
    require_positive_int("compounds_per_year", compounds_per_year)
    if target_amount <= principal:
        return 0.0
    rate_per_period = annual_rate / 100 / compounds_per_year
    periods = math.log(target_amount / principal) / math.log(1 + rate_per_period)
    return periods / compounds_per_year
