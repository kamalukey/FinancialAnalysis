"""Loan calculations for fixed monthly installments (EMI) with monthly compounding.

All rates are annual percentages: pass 8.5 for 8.5% per year.
Tenures are in months.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ._validation import require_non_negative, require_positive, require_positive_int


def _monthly_rate(annual_rate: float) -> float:
    return annual_rate / 100 / 12


def loan_installment(principal: float, annual_rate: float, months: int) -> float:
    """Monthly installment (EMI) for a loan: P * r * (1+r)^n / ((1+r)^n - 1)."""
    require_non_negative("principal", principal)
    require_non_negative("annual_rate", annual_rate)
    require_positive_int("months", months)
    r = _monthly_rate(annual_rate)
    if r == 0:
        return principal / months
    # (1+r)^n - 1 computed via expm1/log1p to stay accurate for very small rates
    growth_minus_one = math.expm1(months * math.log1p(r))
    return principal * r * (growth_minus_one + 1) / growth_minus_one


def loan_amount_for_installment(installment: float, annual_rate: float, months: int) -> float:
    """Largest loan you can repay by paying `installment` each month for `months` months."""
    require_non_negative("installment", installment)
    require_non_negative("annual_rate", annual_rate)
    require_positive_int("months", months)
    r = _monthly_rate(annual_rate)
    if r == 0:
        return installment * months
    return installment * -math.expm1(-months * math.log1p(r)) / r


def tenure_for_installment(principal: float, annual_rate: float, installment: float) -> int:
    """Number of months needed to repay `principal` paying `installment` per month.

    The result is rounded up: the last installment may be smaller than the others.
    Raises ValueError if the installment does not cover the monthly interest.
    """
    require_positive("principal", principal)
    require_non_negative("annual_rate", annual_rate)
    require_positive("installment", installment)
    r = _monthly_rate(annual_rate)
    if r == 0:
        return math.ceil(principal / installment - 1e-9)
    monthly_interest = principal * r
    if installment <= monthly_interest:
        raise ValueError(
            f"installment {installment:.2f} does not cover the first month's interest "
            f"{monthly_interest:.2f}; the loan would never be repaid"
        )
    months = -math.log1p(-principal * r / installment) / math.log1p(r)
    return math.ceil(months - 1e-9)


def rate_for_installment(
    principal: float,
    installment: float,
    months: int,
    tolerance: float = 1e-10,
) -> float:
    """Annual interest rate (percentage) implied by a loan's principal, EMI and tenure.

    Solved numerically with bisection. Raises ValueError if the installments do
    not even repay the principal (which would mean a negative rate).
    """
    require_positive("principal", principal)
    require_positive("installment", installment)
    require_positive_int("months", months)
    if installment * months < principal - 1e-9:
        raise ValueError("total installments are less than the principal; no non-negative rate fits")

    low, high = 0.0, 1.0  # annual rate in percent
    while loan_installment(principal, high, months) < installment:
        high *= 2
        if high > 1e6:
            raise ValueError("implied rate is unrealistically high")

    while high - low > tolerance:
        mid = (low + high) / 2
        if loan_installment(principal, mid, months) < installment:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def total_payment(principal: float, annual_rate: float, months: int) -> float:
    """Total amount paid over the life of the loan."""
    return loan_installment(principal, annual_rate, months) * months


def total_interest_payable(principal: float, annual_rate: float, months: int) -> float:
    """Total interest paid over the life of the loan."""
    return total_payment(principal, annual_rate, months) - principal


@dataclass(frozen=True)
class AmortizationRow:
    month: int
    installment: float
    principal_paid: float
    interest_paid: float
    balance: float


def amortization_schedule(principal: float, annual_rate: float, months: int) -> list[AmortizationRow]:
    """Month-by-month breakdown of each installment into principal and interest."""
    emi = loan_installment(principal, annual_rate, months)
    r = _monthly_rate(annual_rate)
    balance = principal
    rows: list[AmortizationRow] = []
    for month in range(1, months + 1):
        interest = balance * r
        principal_paid = emi - interest
        if month == months:  # absorb floating-point drift in the final row
            principal_paid = balance
            installment = principal_paid + interest
        else:
            installment = emi
        balance -= principal_paid
        rows.append(
            AmortizationRow(
                month=month,
                installment=installment,
                principal_paid=principal_paid,
                interest_paid=interest,
                balance=max(balance, 0.0) if month < months else 0.0,
            )
        )
    return rows
