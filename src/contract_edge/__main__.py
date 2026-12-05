"""Print a contract size. No order is sent."""

import argparse
import sys
from decimal import Decimal

from contract_edge import size


def plain(number, places):
    quant = Decimal(10) ** -places
    text = format(number.quantize(quant), "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def render(result):
    rows = [
        ("model", plain(result.model_prob, 6)),
        ("price", plain(result.price, 6)),
        ("fee", plain(result.fee, 6)),
        ("cost", plain(result.cost, 6)),
        ("edge", plain(result.edge, 6)),
        ("full_kelly", plain(result.full_kelly, 6)),
        ("sized_kelly", plain(result.sized_kelly, 6)),
    ]
    if result.spend is not None:
        rows.append(("spend", f"{result.spend.quantize(Decimal('0.01')):,.2f}"))
        rows.append(("contracts", plain(result.contracts, 6)))
    width = max(len(label) for label, _ in rows)
    return "\n".join(f"{label:<{width}}  {value}" for label, value in rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Size a binary contract that pays 1. Does not send an order.")
    parser.add_argument("--model", required=True, help="Probability the contract pays 1, from 0 to 1")
    parser.add_argument("--price", required=True, help="Price of one contract, in dollars, from 0 to 1")
    parser.add_argument("--fee", default="0", help="Extra dollars added to the price of one contract")
    parser.add_argument("--bankroll", help="Dollars available. Omit to print the fraction only")
    parser.add_argument("--kelly", default="0.25", help="Fraction of full Kelly. Default 0.25")
    parser.add_argument("--cap", help="Maximum fraction of bankroll to spend")
    parser.add_argument("--fractional", action="store_true", help="Allow a fraction of a contract")
    args = parser.parse_args(argv)
    try:
        result = size(
            args.model,
            args.price,
            fee=args.fee,
            bankroll=args.bankroll,
            fraction=args.kelly,
            cap=args.cap,
            whole=not args.fractional,
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(render(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
