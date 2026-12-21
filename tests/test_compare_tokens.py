import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from compare_tokens import compare, tokens


class TestCompare(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def pair(self, a, b):
        paths = []
        for name, body in (("원문.html", a), ("수정본.html", b)):
            p = os.path.join(self.dir.name, name)
            with open(p, "w", encoding="utf-8") as f:
                f.write("<html><body><p>%s</p></body></html>" % body)
            paths.append(p)
        return compare(*paths)

    def test_tokens_counts_numbers_and_identifiers(self):
        c = tokens("AES-128은 10라운드, 16 GB/s, TZC-400")
        self.assertEqual(c["AES-128"], 1)
        self.assertEqual(c["10"], 1)
        self.assertEqual(c["16"], 1)
        self.assertEqual(c["TZC-400"], 1)

    def test_same_content_reordered_is_clean(self):
        r = self.pair("지연은 10 ns, 속도는 16 GB/s", "속도는 16 GB/s이고 지연은 10 ns")
        self.assertEqual(r, {"missing": [], "added": []})

    def test_changed_number_is_reported(self):
        self.assertEqual(self.pair("지연은 10 ns", "지연은 20 ns"), {"missing": ["10"], "added": ["20"]})

    def test_dropped_identifier_is_reported(self):
        self.assertEqual(self.pair("SMMU와 TZASC", "SMMU"), {"missing": ["TZASC"], "added": []})

    def test_repeated_token_count_matters(self):
        self.assertEqual(self.pair("VF VF VF", "VF")["missing"], ["VF", "VF"])

    def test_number_with_comma_is_one_token(self):
        self.assertEqual(tokens("정확히 4,217 cycle")["4,217"], 1)


if __name__ == "__main__":
    unittest.main()
