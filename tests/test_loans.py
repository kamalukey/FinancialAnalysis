import pytest

from financial_analysis import (
    amortization_schedule,
    loan_amount_for_installment,
    loan_installment,
    rate_for_installment,
    tenure_for_installment,
    total_interest_payable,
)
from financial_analysis.__main__ import main


def test_emi_known_value():
    # 10,00,000 at 8.5% for 20 years: standard bank calculators give 8,678.23
    assert loan_installment(1_000_000, 8.5, 240) == pytest.approx(8_678.23, abs=0.01)


def test_emi_zero_rate():
    assert loan_installment(12_000, 0, 12) == pytest.approx(1_000)


def test_loan_amount_is_inverse_of_emi():
    emi = loan_installment(500_000, 9, 60)
    assert loan_amount_for_installment(emi, 9, 60) == pytest.approx(500_000)


def test_loan_amount_zero_rate():
    assert loan_amount_for_installment(1_000, 0, 24) == pytest.approx(24_000)


def test_tenure_is_inverse_of_emi():
    emi = loan_installment(500_000, 9, 60)
    assert tenure_for_installment(500_000, 9, emi) == 60


def test_tenure_rounds_up():
    # Paying slightly less than the 60-month EMI needs one more month
    emi = loan_installment(500_000, 9, 60)
    assert tenure_for_installment(500_000, 9, emi - 50) == 61


def test_tenure_zero_rate():
    assert tenure_for_installment(10_000, 0, 3_000) == 4


def test_tenure_installment_too_small():
    # Monthly interest on 1,00,000 at 12% is 1,000
    with pytest.raises(ValueError, match="does not cover"):
        tenure_for_installment(100_000, 12, 1_000)


def test_rate_is_inverse_of_emi():
    emi = loan_installment(750_000, 10.25, 84)
    assert rate_for_installment(750_000, emi, 84) == pytest.approx(10.25, abs=1e-6)


def test_rate_zero():
    assert rate_for_installment(12_000, 1_000, 12) == pytest.approx(0, abs=1e-6)


def test_rate_impossible():
    with pytest.raises(ValueError):
        rate_for_installment(12_000, 900, 12)


def test_total_interest():
    emi = loan_installment(1_000_000, 8.5, 240)
    assert total_interest_payable(1_000_000, 8.5, 240) == pytest.approx(emi * 240 - 1_000_000)


def test_amortization_schedule():
    rows = amortization_schedule(100_000, 12, 12)
    assert len(rows) == 12
    assert rows[0].interest_paid == pytest.approx(1_000)
    assert rows[-1].balance == 0
    assert sum(r.principal_paid for r in rows) == pytest.approx(100_000)
    assert sum(r.interest_paid for r in rows) == pytest.approx(total_interest_payable(100_000, 12, 12))


def test_invalid_months():
    with pytest.raises(ValueError):
        loan_installment(1_000, 5, 0)
    with pytest.raises(ValueError):
        loan_installment(1_000, 5, 12.5)


def test_cli_emi(capsys):
    assert main(["emi", "--principal", "1000000", "--rate", "8.5", "--months", "240"]) == 0
    assert "8,678.23" in capsys.readouterr().out


def test_cli_error(capsys):
    assert main(["tenure", "--principal", "100000", "--rate", "12", "--installment", "500"]) == 2
    assert "error:" in capsys.readouterr().err
