import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

source = (
    Path(__file__).resolve().parents[1]
    / "skills/sdv-web-release/scripts/web_receipt.py"
)
spec = importlib.util.spec_from_file_location("web_receipt", source)
web_receipt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(web_receipt)


class ReceiptTest(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 40
        self.contexts = {
            "nodes": [
                {"name": "lib", "conclusion": "SUCCESS"},
                {"name": "evidence", "conclusion": "SUCCESS"},
                {"name": "bot", "conclusion": "NEUTRAL"},
            ]
        }
        self.commit = {
            "oid": self.sha,
            "statusCheckRollup": {"contexts": self.contexts},
        }
        self.pr = {
            "url": "example",
            "state": "MERGED",
            "baseRefName": "main",
            "headRefOid": self.sha,
            "mergeCommit": {"oid": "b" * 40},
            "commits": {"nodes": [{"commit": self.commit}]},
            "reviewThreads": {"nodes": []},
        }
        self.deployed = {"state": "success", "sha": "b" * 40}

    def check(self):
        return web_receipt.receipt(self.pr, self.sha, self.deployed)

    def test_neutral_is_preserved_and_route_never_assumed(self):
        report = self.check()
        self.assertEqual(report["attention"], [])
        self.assertEqual(report["checks"][-1]["result"], "NEUTRAL")
        self.assertFalse(report["route_verified"])

    def test_skipped_required_check_and_pending_status(self):
        self.contexts["nodes"][0]["conclusion"] = "SKIPPED"
        self.contexts["nodes"].append({"context": "Vercel", "state": "PENDING"})
        self.assertEqual(len(self.check()["attention"]), 2)

    def test_wrong_base(self):
        self.pr["baseRefName"] = "staging"
        self.assertIn("Base is not main", self.check()["attention"])

    def test_missing_rollup(self):
        self.commit["statusCheckRollup"] = None
        self.assertEqual(len(self.check()["attention"]), 2)

    def test_stale_head_partial_data_and_unresolved_thread(self):
        self.pr["headRefOid"] = "c" * 40
        self.contexts["pageInfo"] = {"hasNextPage": True}
        self.pr["reviewThreads"]["nodes"].append(
            {"path": "page.tsx", "isResolved": False}
        )
        self.assertEqual(len(self.check()["attention"]), 3)

    def test_open_pr_test_merge_is_not_production(self):
        self.pr["state"] = "OPEN"
        self.assertIsNone(self.check()["merge"])
        self.assertTrue(self.check()["attention"])

    def test_wrong_or_inactive_deployment(self):
        self.deployed["sha"] = self.sha
        self.assertTrue(self.check()["attention"])
        self.deployed.update(sha="b" * 40, state="inactive")
        self.assertTrue(self.check()["attention"])

    def test_empty_deployment_status(self):
        responses = [
            {"data": {"repository": {"pullRequest": self.pr}}},
            [{"id": 123, "sha": "b" * 40}],
            [],
        ]
        with patch.object(web_receipt, "gh", side_effect=responses):
            self.assertTrue(web_receipt.collect(428, self.sha)["attention"])
