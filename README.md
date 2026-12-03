# Financial Analysis

Interest and loan calculators in pure Python (standard library only).

Conventions: rates are annual percentages (`8.5` means 8.5%), loan tenures are in months,
loans use monthly compounding, and invalid inputs raise `ValueError`.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## Library

```python
from financial_analysis import (
    simple_interest, compound_interest, loan_installment,
    loan_amount_for_installment, tenure_for_installment, rate_for_installment,
    amortization_schedule,
)

simple_interest(10_000, 5, 3)                 # 1500.0
compound_interest(10_000, 10, 2, 1)           # 2100.0 (yearly compounding)
loan_installment(1_000_000, 8.5, 240)         # 8678.23  (EMI)
loan_amount_for_installment(25_000, 9, 60)    # loan you can afford at 25,000/month
tenure_for_installment(500_000, 9, 12_000)    # months to repay at 12,000/month
rate_for_installment(500_000, 10_379, 60)     # implied annual rate
```

| Module | Functions |
| --- | --- |
| `interest` | `simple_interest`, `simple_interest_amount`, `compound_interest`, `compound_amount`, `continuous_compound_amount`, `effective_annual_rate`, `years_to_reach` |
| `loans` | `loan_installment`, `loan_amount_for_installment`, `tenure_for_installment`, `rate_for_installment`, `total_payment`, `total_interest_payable`, `amortization_schedule` |

## Command line

```powershell
python -m financial_analysis emi --principal 1000000 --rate 8.5 --months 240 --schedule
python -m financial_analysis loan-amount --installment 25000 --rate 9 --months 60
python -m financial_analysis tenure --principal 500000 --rate 9 --installment 12000
python -m financial_analysis rate --principal 500000 --installment 10379 --months 60
python -m financial_analysis simple --principal 10000 --rate 5 --years 3
python -m financial_analysis compound --principal 10000 --rate 10 --years 2 --per-year 1
```
