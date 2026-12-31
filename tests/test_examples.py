"""Checks for the constructed example case."""

import json
import unittest
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent / "data/synthetic_examples/sale-017.json"


class ExampleCaseTest(unittest.TestCase):
    def test_unknown_facts_have_no_value(self) -> None:
        facts = json.loads(CASE.read_text(encoding="utf-8"))["facts"]
        self.assertEqual(len({fact["key"] for fact in facts}), len(facts))
        for fact in facts:
            self.assertTrue(fact["source"])
            self.assertEqual(fact["value"] is None, fact["state"] == "unknown")


if __name__ == "__main__":
    unittest.main()
