"""Command-line interface: python -m financial_analysis <command> [options]."""

from __future__ import annotations

import argparse
import sys

from . import interest, loans


def _money(value: float) -> str:
    return f"{value:,.2f}"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="financial_analysis",
        description="Interest and loan calculators. Rates are annual percentages (8.5 = 8.5%).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("simple", help="simple interest")
    p.add_argument("--principal", type=float, required=True)
    p.add_argument("--rate", type=float, required=True)
    p.add_argument("--years", type=float, required=True)

    p = sub.add_parser("compound", help="compound interest")
    p.add_argument("--principal", type=float, required=True)
    p.add_argument("--rate", type=float, required=True)
    p.add_argument("--years", type=float, required=True)
    p.add_argument("--per-year", type=int, default=12, help="compounding periods per year (default 12)")

    p = sub.add_parser("emi", help="monthly installment for a loan")
    p.add_argument("--principal", type=float, required=True)
    p.add_argument("--rate", type=float, required=True)
    p.add_argument("--months", type=int, required=True)
    p.add_argument("--schedule", action="store_true", help="print the amortization schedule")

    p = sub.add_parser("loan-amount", help="loan you can afford for a given monthly installment")
    p.add_argument("--installment", type=float, required=True)
    p.add_argument("--rate", type=float, required=True)
    p.add_argument("--months", type=int, required=True)

    p = sub.add_parser("tenure", help="months needed to repay a loan at a given installment")
    p.add_argument("--principal", type=float, required=True)
    p.add_argument("--rate", type=float, required=True)
    p.add_argument("--installment", type=float, required=True)

    p = sub.add_parser("rate", help="interest rate implied by principal, installment and tenure")
    p.add_argument("--principal", type=float, required=True)
    p.add_argument("--installment", type=float, required=True)
    p.add_argument("--months", type=int, required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        if args.command == "simple":
            si = interest.simple_interest(args.principal, args.rate, args.years)
            print(f"Interest:     {_money(si)}")
            print(f"Total amount: {_money(args.principal + si)}")
        elif args.command == "compound":
            amount = interest.compound_amount(args.principal, args.rate, args.years, args.per_year)
            print(f"Interest:     {_money(amount - args.principal)}")
            print(f"Total amount: {_money(amount)}")
        elif args.command == "emi":
            emi = loans.loan_installment(args.principal, args.rate, args.months)
            total = emi * args.months
            print(f"Monthly installment: {_money(emi)}")
            print(f"Total interest:      {_money(total - args.principal)}")
            print(f"Total payment:       {_money(total)}")
            if args.schedule:
                print()
                print(f"{'Month':>5} {'Installment':>14} {'Principal':>14} {'Interest':>14} {'Balance':>16}")
                for row in loans.amortization_schedule(args.principal, args.rate, args.months):
                    print(
                        f"{row.month:>5} {_money(row.installment):>14} {_money(row.principal_paid):>14} "
                        f"{_money(row.interest_paid):>14} {_money(row.balance):>16}"
                    )
        elif args.command == "loan-amount":
            amount = loans.loan_amount_for_installment(args.installment, args.rate, args.months)
            print(f"Affordable loan amount: {_money(amount)}")
        elif args.command == "tenure":
            months = loans.tenure_for_installment(args.principal, args.rate, args.installment)
            years, rem = divmod(months, 12)
            print(f"Months to repay: {months} ({years} years {rem} months)")
        elif args.command == "rate":
            rate = loans.rate_for_installment(args.principal, args.installment, args.months)
            print(f"Implied annual rate: {rate:.4f}%")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
