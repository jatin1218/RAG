import json
import unittest
from pathlib import Path

from audit import decide


def sample(name):
    path = Path(__file__).parent / "examples" / (name + ".json")
    return json.loads(path.read_text())


class AuditTests(unittest.TestCase):
    def test_example_decisions(self):
        for name in ("accept", "revise", "reject"):
            with self.subTest(name=name):
                self.assertEqual(decide(sample(name)), name.upper())

    def test_untraceable_quote(self):
        record = sample("accept")
        record["claims"][0]["evidence"][0]["quote"] = "invented wording"
        with self.assertRaises(ValueError):
            decide(record)

    def test_missing_check(self):
        record = sample("accept")
        del record["claims"][0]["checks"]["context"]
        with self.assertRaises(ValueError):
            decide(record)

    def test_incomplete_coverage(self):
        record = sample("accept")
        record["coverage_confirmed"] = False
        with self.assertRaises(ValueError):
            decide(record)

    def test_missed_question(self):
        record = sample("accept")
        record["question_answered"] = False
        self.assertEqual(decide(record), "REVISE")

    def test_block_overrides_fix(self):
        record = sample("revise")
        record["claims"].extend(sample("reject")["claims"])
        record["claims"][-1]["evidence"] = []
        self.assertEqual(decide(record), "REJECT")
