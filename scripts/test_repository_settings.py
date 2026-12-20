import json
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("repository-settings")


class RepositorySettingsTests(unittest.TestCase):
    def setUp(self):
        script = runpy.run_path(str(SCRIPT))
        self.main = script["main"]
        self.policy = script["load_policy"]()
        self.live = dict(self.policy, private=False)
        self.read = patch("subprocess.check_output").start()
        self.write = patch("subprocess.run").start()
        self.addCleanup(patch.stopall)
        self.read.side_effect = lambda command: json.dumps({"data": {"repository": self.live}})

    def invoke(self, mode):
        with patch.object(sys, "argv", [str(SCRIPT), mode]):
            return self.main()

    def test_matching_apply_is_read_only(self):
        self.assertEqual(self.invoke("apply"), 0)
        self.write.assert_not_called()

    def test_check_reports_drift_without_writing(self):
        self.live["has_wiki"] = not self.policy["has_wiki"]
        self.assertEqual(self.invoke("check"), 1)
        self.write.assert_not_called()

    def test_apply_updates_only_managed_drift_and_verifies(self):
        self.live["has_projects"] = not self.policy["has_projects"]
        self.write.side_effect = lambda *args, **kw: self.live.update(self.policy)
        self.assertEqual(self.invoke("apply"), 0)
        self.assertEqual(self.read.call_count, 2)
        self.assertEqual(self.write.call_args.args[0], [
            "gh", "api", "repos/jfmercer/agents", "--method", "PATCH", "--silent",
            "-F", "has_projects=" + json.dumps(self.policy["has_projects"]),
        ])

    def test_failed_verification(self):
        self.live["squash_merge_commit_title"] = "unexpected"
        with self.assertRaisesRegex(ValueError, "still differ"):
            self.invoke("apply")
        self.assertEqual(self.write.call_args.args[0][6:], [
            "-f", "squash_merge_commit_title=" + self.policy["squash_merge_commit_title"],
            "-f", "squash_merge_commit_message=" + self.policy["squash_merge_commit_message"],
        ])

    def test_hidden_setting_prevents_apply(self):
        del self.live["allow_auto_merge"]
        with self.assertRaisesRegex(ValueError, "omitted"):
            self.invoke("apply")
        self.write.assert_not_called()

    def test_null_setting_prevents_apply(self):
        self.live["allow_merge_commit"] = None
        with self.assertRaisesRegex(ValueError, "omitted"):
            self.invoke("apply")
        self.write.assert_not_called()

    def test_partial_graphql_response_prevents_apply(self):
        self.read.side_effect = None
        self.read.return_value = json.dumps({"data": {"repository": self.live}, "errors": [{}]})
        with self.assertRaisesRegex(ValueError, "GraphQL"):
            self.invoke("apply")
        self.write.assert_not_called()

    def test_invalid_policy_prevents_apply(self):
        for change in ({"private": True}, {"has_wiki": "false"}, {"allow_squash_merge": False}):
            with patch.object(Path, "read_text", return_value=json.dumps(dict(self.policy, **change))):
                with self.assertRaises(ValueError):
                    self.invoke("apply")
        self.write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
