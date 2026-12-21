"""Tests for the pure parts of training/arxiv_set.py:  python -I training/tests/test_arxiv_set.py"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent)]
import arxiv_set as A  # noqa: E402

FEED = """<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
<entry><id>http://arxiv.org/abs/2601.01234v2</id><published>2026-01-05T10:00:00Z</published>
<title>A  new
 notion</title><summary>We introduce the notion of
 a thing.</summary><arxiv:comment>25 pages, 2 figures</arxiv:comment>
<category term="math.AG"/><category term="math.CT"/></entry>
<entry><id>http://arxiv.org/abs/math/0101001v1</id><published>2025-01-05T10:00:00Z</published>
<title>Old</title><summary>nothing</summary><category term="math.AT"/></entry></feed>"""


class T(unittest.TestCase):
    def test_parse(self):
        e = A.parse_atom(FEED)
        self.assertEqual(len(e), 2)
        self.assertEqual(e[0]["id"], "2601.01234")
        self.assertEqual(e[0]["title"], "A new notion")
        self.assertEqual(e[0]["abstract"], "We introduce the notion of a thing.")
        self.assertEqual(e[0]["cats"], ["math.AG", "math.CT"])
        self.assertEqual(e[0]["pages"], 25)
        self.assertEqual(e[1]["id"], "math/0101001")
        self.assertIsNone(e[1]["pages"])

    def test_filter(self):
        self.assertTrue(A.abstract_ok("Here WE introduce the\nnotion of X."))
        self.assertTrue(A.abstract_ok("This gives a new notion of purity."))
        self.assertFalse(A.abstract_ok("We prove a theorem about notions."))

    def test_pages(self):
        self.assertEqual(A.pages_of("v2, 12 Pages"), 12)
        self.assertIsNone(A.pages_of("to appear"))

    def test_choose(self):
        e = A.parse_atom(FEED)
        self.assertEqual(A.choose(e), [])  # January is before MIN_DATE
        e[0]["published"] = "2026-09-02T00:00:00Z"
        self.assertEqual([c["id"] for c in A.choose(e)], ["2601.01234"])  # 2025 and non-matching dropped
        long = dict(e[0], id="2601.9", pages=80)
        self.assertEqual(A.choose([long]), [])
        self.assertEqual(A.choose([dict(e[0], id="2601.8", cats=["cs.LO", "math.CT"])]), [])

    def test_cap(self):
        rs = [{"id": f"{w}#{i}", "work": w} for w in "ab" for i in range(5)]
        out = A.cap(rs, 4)
        self.assertEqual(sorted(r["id"] for r in out), ["a#0", "a#1", "b#0", "b#1"])
        self.assertEqual(len(A.cap(rs, 40)), 10)


if __name__ == "__main__":
    unittest.main()
