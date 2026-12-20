import ast
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from finance_core import evaluate
from uncertainty import simulate


class UncertaintyTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        assumptions = pd.read_csv(
            ROOT / "reports/tables/financial_assumptions.csv"
        )

        cls.base = assumptions.query(
            "scenario == 'Base'"
        ).iloc[0].to_dict()

        cls.base["adoption"] = ast.literal_eval(
            cls.base["adoption"]
        )

        clients = pd.read_csv(
            next((ROOT / "data").rglob("clients.csv"))
        )

        interactions = pd.read_csv(
            next((ROOT / "data").rglob("interactions.csv"))
        )

        cls.args = (
            len(clients),
            clients.initial_aum_rub.sum(),
            len(interactions)
        )

    def test_negative_retention(self):
        values = []

        for effect in [-1, 0, 1]:
            _, result = evaluate(
                {**self.base, "churn_reduction_pp": effect},
                *self.args,
                0.18
            )
            values.append(result["npv_rub"])

        self.assertLess(values[0], values[1])
        self.assertLess(values[1], values[2])

    def test_reproducibility(self):
        a = simulate(
            self.base, *self.args, draws=1000, seed=2026
        )
        b = simulate(
            self.base, *self.args, draws=1000, seed=2026
        )

        pd.testing.assert_frame_equal(a, b)

    def test_simulation_quality(self):
        result = simulate(
            self.base, *self.args, draws=1000, seed=2026
        )

        self.assertEqual(len(result), 1000)
        self.assertFalse(result.isna().any().any())
        self.assertTrue(
            (result["churn_reduction_pp"] < 0).any()
        )

    def test_financial_reconciliation(self):
        result = simulate(
            self.base, *self.args, draws=1000, seed=2026
        )

        for _, row in result.sample(
            30, random_state=2026
        ).iterrows():

            params = {
                **self.base,
                **row.drop("npv_rub").to_dict()
            }

            _, expected = evaluate(
                params, *self.args, 0.18
            )

            self.assertAlmostEqual(
                row["npv_rub"],
                expected["npv_rub"],
                places=5
            )


if __name__ == "__main__":
    unittest.main()
