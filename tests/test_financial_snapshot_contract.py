import unittest

from scripts.validate_financial_snapshots import SCENARIOS, validate_scenario


class FinancialSnapshotContractTest(unittest.TestCase):
    def test_all_saved_scenarios_have_valid_contract(self):
        self.assertEqual(SCENARIOS, ("conservative", "base", "optimistic"))
        for name in SCENARIOS:
            with self.subTest(scenario=name):
                self.assertEqual(validate_scenario(name), [])


if __name__ == "__main__":
    unittest.main()
