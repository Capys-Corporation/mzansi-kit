"""Building side by side: every thing gets made once, and no program overwrites what another one wrote."""
import concurrent.futures
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from kit import share  # noqa: E402


class Share(unittest.TestCase):
    def test_the_shares_hold_everything_once(self):
        names = ["thing%d" % i for i in range(702)]
        for jobs in (1, 3, 7):
            shares = [share.take(["--share", "%d/%d" % (i, jobs)], names) for i in range(jobs)]
            self.assertEqual(sorted(sum(shares, [])), sorted(names))
            self.assertLessEqual(max(map(len, shares)) - min(map(len, shares)), 1)

    def test_without_a_share_the_list_and_the_other_words_stay(self):
        words = ["gate", "--share", "0/2"]
        self.assertEqual(share.take(["gate"], ["a", "b"]), ["a", "b"])
        share.take(words, ["a", "b"])
        self.assertEqual(words, ["gate"])

    def test_programs_that_write_at_the_same_moment_lose_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "stats.json")
            with concurrent.futures.ThreadPoolExecutor(8) as pool:
                list(pool.map(lambda i: share.add_to(path, {"thing%d" % i: i}), range(40)))
            with open(path) as handle:
                self.assertEqual(len(json.load(handle)), 40)
            self.assertEqual(os.listdir(tmp), ["stats.json"])


if __name__ == "__main__":
    unittest.main()
