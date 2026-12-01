import json
import unittest
from pathlib import Path
from checker import check_answer

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = (ROOT / "policy.txt").read_text(encoding="utf-8")
CASES = json.loads((ROOT / "examples" / "cases.json").read_text(encoding="utf-8"))

class CheckerExamplesTest(unittest.TestCase):
    def test_three_example_cases(self):
        for case in CASES:
            with self.subTest(case=case["name"]):
                self.assertEqual(check_answer(REFERENCE, case["answer"])["overall"], case["expected"])

    def test_claims_are_checked_individually(self):
        result = check_answer(REFERENCE, "Digital gift cards are non-refundable. Customers receive free overnight shipping.")
        self.assertEqual(len(result["claims"]), 2)
        self.assertEqual(result["claims"][0]["verdict"], "SUPPORTED")
        self.assertEqual(result["claims"][1]["verdict"], "NOT_SUPPORTED")

if __name__ == "__main__":
    unittest.main()
