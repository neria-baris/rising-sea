import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import build  # noqa: E402


class LeakTest(unittest.TestCase):
    def test_accent_and_case_insensitive(self):
        self.assertEqual(build.leaks("Consider an ETALE cover of X.", ["étale"]), ["étale"])

    def test_whole_words_only(self):
        self.assertEqual(build.leaks("The flatness of modules", ["flat"]), [])
        self.assertEqual(build.leaks("a flat module", ["flat"]), ["flat"])

    def test_short_terms_ignored(self):
        self.assertEqual(build.leaks("an X over S", ["X"]), [])


class SplitTest(unittest.TestCase):
    def test_every_author_has_a_test_group(self):
        groups = {"grothendieck": {f"g{i}" for i in range(20)}, "deligne": {"d1"}, "illusie": {"i1", "i2"}}
        test = build.split(groups)
        for gs in groups.values():
            self.assertTrue(test & gs)
        self.assertEqual(len(test & groups["grothendieck"]), 3)

    def test_deterministic(self):
        groups = {"a": {f"g{i}" for i in range(10)}}
        self.assertEqual(build.split(groups), build.split(groups))


class AuthorTest(unittest.TestCase):
    def test_authors(self):
        self.assertEqual(build.author("sga4_1"), "grothendieck")
        self.assertEqual(build.author("deligne_weil2"), "deligne")
        self.assertEqual(build.author("illusie_1"), "illusie")
        self.assertEqual(build.author("weil1951"), "weil")

    def test_single_group_author_split_by_record(self):
        by_group = {"weil": False, "grothendieck": True}
        self.assertEqual(build.split_key({"author": "weil", "group": "g", "id": "r1"}, by_group), "r1")
        self.assertEqual(build.split_key({"author": "grothendieck", "group": "g", "id": "r1"}, by_group), "g")


if __name__ == "__main__":
    unittest.main()
