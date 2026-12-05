"""Size a buy of a binary contract that pays 1. This package does not send orders."""

from decimal import Decimal, ROUND_DOWN
from dataclasses import dataclass

__all__ = ["Sizing", "size"]


def _decimal(name, value):
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        return Decimal(str(value))
    try:
        return Decimal(value)
    except Exception as exc:
        raise ValueError(f"{name} must be a number") from exc


def _between(name, value, low, high):
    number = _decimal(name, value)
    if number < low or number > high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return number


@dataclass(frozen=True)
class Sizing:
    model_prob: Decimal
    price: Decimal
    fee: Decimal
    cost: Decimal
    edge: Decimal
    full_kelly: Decimal
    sized_kelly: Decimal
    spend: Decimal | None
    contracts: Decimal | None


def size(model_prob, price, fee=0, bankroll=None, fraction=1, cap=None, whole=True):
    """Fraction of bankroll to spend buying a contract that pays 1.

    ``fee`` is extra dollars added to the price of one contract. ``fraction``
    scales full Kelly. ``cap`` is the maximum fraction of bankroll to spend.
    Whole contracts are floored. A non-positive edge sizes to zero.
    """
    model = _between("model_prob", model_prob, Decimal(0), Decimal(1))
    px = _between("price", price, Decimal(0), Decimal(1))
    fee_d = _decimal("fee", fee)
    if fee_d < 0:
        raise ValueError("fee must be zero or positive")
    kelly = _between("fraction", fraction, Decimal(0), Decimal(1))
    cap_d = None if cap is None else _between("cap", cap, Decimal(0), Decimal(1))
    cash = None if bankroll is None else _decimal("bankroll", bankroll)
    if cash is not None and cash < 0:
        raise ValueError("bankroll must be zero or positive")

    cost = px + fee_d
    if cost <= 0:
        raise ValueError("price plus fee must be greater than 0")
    if cost > 1:
        raise ValueError("price plus fee must be at most 1")

    edge = model - cost
    if edge <= 0 or cost == 1:
        full = Decimal(0)
    else:
        full = edge / (1 - cost)
    sized = full * kelly
    if cap_d is not None:
        sized = min(sized, cap_d)

    spend = None
    contracts = None
    if cash is not None:
        raw_spend = cash * sized
        if sized == 0:
            contracts = Decimal(0)
            spend = Decimal(0)
        elif whole:
            contracts = (raw_spend / cost).to_integral_value(ROUND_DOWN)
            spend = contracts * cost
        else:
            contracts = raw_spend / cost
            spend = raw_spend

    return Sizing(
        model_prob=model,
        price=px,
        fee=fee_d,
        cost=cost,
        edge=edge,
        full_kelly=full,
        sized_kelly=sized,
        spend=spend,
        contracts=contracts,
    )
