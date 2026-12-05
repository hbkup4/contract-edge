import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

from contract_edge import size
from contract_edge.__main__ import main, render


ROOT = Path(__file__).parents[1]


class SizeTests(unittest.TestCase):
    def test_quarter_kelly_hits_the_cap_and_floors_contracts(self):
        result = size("0.62", "0.48", fee="0.01", bankroll="1000", fraction="0.25", cap="0.06")
        self.assertEqual(result.cost, Decimal("0.49"))
        self.assertEqual(result.edge, Decimal("0.13"))
        self.assertEqual(result.full_kelly, Decimal("0.13") / Decimal("0.51"))
        self.assertEqual(result.sized_kelly, Decimal("0.06"))
        self.assertEqual(result.contracts, Decimal(122))
        self.assertEqual(result.spend, Decimal("59.78"))

    def test_no_edge_sizes_to_zero(self):
        result = size("0.40", "0.48", bankroll="1000")
        self.assertEqual(result.edge, Decimal("-0.08"))
        self.assertEqual(result.full_kelly, Decimal(0))
        self.assertEqual(result.contracts, Decimal(0))
        self.assertEqual(result.spend, Decimal(0))

    def test_fraction_without_bankroll_stops_at_the_kelly_number(self):
        result = size("0.62", "0.48", fee="0.01", fraction="0.25")
        self.assertIsNone(result.spend)
        self.assertIsNone(result.contracts)
        self.assertEqual(result.sized_kelly, (Decimal("0.13") / Decimal("0.51")) * Decimal("0.25"))

    def test_fee_above_the_payout_is_rejected(self):
        with self.assertRaises(ValueError):
            size("0.9", "0.8", fee="0.3")

    def test_render_matches_the_sample(self):
        result = size("0.62", "0.48", fee="0.01", bankroll="1000", fraction="0.25", cap="0.06")
        self.assertEqual(
            render(result),
            "\n".join(
                [
                    "model        0.62",
                    "price        0.48",
                    "fee          0.01",
                    "cost         0.49",
                    "edge         0.13",
                    "full_kelly   0.254902",
                    "sized_kelly  0.06",
                    "spend        59.78",
                    "contracts    122",
                ]
            ),
        )


class CliTests(unittest.TestCase):
    def test_module_prints_the_sample(self):
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "contract_edge",
                "--model",
                "0.62",
                "--price",
                "0.48",
                "--fee",
                "0.01",
                "--bankroll",
                "1000",
                "--kelly",
                "0.25",
                "--cap",
                "0.06",
            ],
            cwd=ROOT,
            env={**dict(**{k: v for k, v in __import__("os").environ.items()}), "PYTHONPATH": str(ROOT / "src")},
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("contracts    122", completed.stdout)
        self.assertEqual(completed.returncode, 0)

    def test_main_rejects_a_probability_above_one(self):
        self.assertEqual(main(["--model", "1.2", "--price", "0.4"]), 1)


if __name__ == "__main__":
    unittest.main()
