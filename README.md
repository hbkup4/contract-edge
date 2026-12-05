# contract-edge

Sizes a buy of a binary contract that pays $1. A model probability, a price, a fee, and an optional bankroll go in. The edge, the Kelly fraction, the dollars to spend, and the whole-contract count come out.

This program does not connect to a broker and does not send an order.

## Formula

One contract costs `price + fee` and pays $1 if it finishes in the money. The fee is extra dollars added to the price. It is not returned.

```
cost = price + fee
edge = model probability - cost
full Kelly = edge / (1 - cost)
```

Full Kelly is the fraction of bankroll to spend on the contracts. It is zero when the edge is not positive. `--kelly` scales that fraction. The default is 0.25. `--cap` is a hard maximum fraction of bankroll. Whole contracts are floored, and the spend is the cost of those contracts.

To size the other side, pass that side's price and the probability that the other side pays.

## Run

Python 3.11 or newer.

```
PYTHONPATH=src python -m contract_edge --model 0.62 --price 0.48 --fee 0.01 --bankroll 1000 --kelly 0.25 --cap 0.06
```

```
model        0.62
price        0.48
fee          0.01
cost         0.49
edge         0.13
full_kelly   0.254902
sized_kelly  0.06
spend        59.78
contracts    122
```

Omit `--bankroll` to print the fraction only. `--fractional` keeps a partial contract.

## Tests

```
PYTHONPATH=src python -m unittest discover -s tests
```
