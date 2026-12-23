import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from find_docs import find_docs
from next_path import next_path


def touch(p):
    open(p, "w").close()


class TestNextPath(unittest.TestCase):
    def test_free_path_is_returned_as_is(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "문서 이름.review.html")
            self.assertEqual(next_path(p), p)

    def test_existing_path_gets_suffix(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "문서 이름.review.html")
            touch(p)
            self.assertEqual(next_path(p), os.path.join(d, "문서 이름.review.2.html"))
            touch(os.path.join(d, "문서 이름.review.2.html"))
            self.assertEqual(next_path(p), os.path.join(d, "문서 이름.review.3.html"))


class TestFindDocs(unittest.TestCase):
    def test_find_docs_filters_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("a.md", "b.html", "b.rewritten.html", "c.review.html", "d.png"):
                touch(os.path.join(d, n))
            os.mkdir(os.path.join(d, "sub"))
            touch(os.path.join(d, "sub", "e.md"))
            self.assertEqual(find_docs(d), [os.path.join(d, "a.md"), os.path.join(d, "b.html")])

    def test_find_docs_accepts_all_six_extensions(self):
        with tempfile.TemporaryDirectory() as d:
            names = ["a.docx", "b.htm", "c.html", "d.md", "e.pdf", "f.txt"]
            for n in names:
                touch(os.path.join(d, n))
            self.assertEqual([os.path.basename(p) for p in find_docs(d)], names)

    def test_summary_output_is_not_a_document(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("a.md", "a.summary.html"):
                touch(os.path.join(d, n))
            self.assertEqual([os.path.basename(x) for x in find_docs(d)], ["a.md"])

    def test_resolved_output_is_not_a_document(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("a.md", "a.rewritten.resolved.md"):
                touch(os.path.join(d, n))
            touch(os.path.join(d, "b.resolved.html"))
            self.assertEqual([os.path.basename(x) for x in find_docs(d)], ["a.md"])


if __name__ == "__main__":
    unittest.main()
