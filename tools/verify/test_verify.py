import copy
import json
import pathlib
import unittest
from verify import check_docs, check_evidence, no_duplicate_keys

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples/minimal-app"


class VerifyTests(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((ROOT / "policy/checks.json").read_text())
        self.current = json.loads((EXAMPLE / "current.json").read_text())
        self.report = json.loads((EXAMPLE / "evidence.json").read_text())

    def check(self):
        check_evidence(self.policy, self.current, self.report)

    def test_valid_record(self):
        self.check()

    def test_valid_docs(self):
        check_docs(ROOT)

    def test_duplicate_pass_and_not_run(self):
        self.report["not_run"].append("mock-e2e")
        with self.assertRaisesRegex(ValueError, "重复"):
            self.check()

    def test_duplicate_pass(self):
        self.report["checks"].append(copy.deepcopy(self.report["checks"][2]))
        with self.assertRaisesRegex(ValueError, "重复"):
            self.check()

    def test_expired_candidate(self):
        for field in ("base", "head", "tree"):
            with self.subTest(field=field):
                self.current["candidate"][field] = "e" * 40
                with self.assertRaisesRegex(ValueError, "旧证据失效"):
                    self.check()
                self.current["candidate"][field] = self.report["candidate"][field]

    def test_result_belongs_to_another_candidate(self):
        self.report["checks"][2]["candidate"]["tree"] = "e" * 40
        with self.assertRaisesRegex(ValueError, "不属于"):
            self.check()

    def test_missing_required_result(self):
        del self.report["checks"][2]
        with self.assertRaisesRegex(ValueError, "mock-e2e: 必测未通过"):
            self.check()

    def test_required_result_not_passed(self):
        for state in ("failed", "not_run", "cancelled", "running", "skipped"):
            with self.subTest(state=state):
                self.report["checks"][2]["status"] = state
                with self.assertRaisesRegex(ValueError, "mock-e2e: 必测未通过"):
                    self.check()

    def test_mock_pass_needs_valid_exit_and_receipt(self):
        for field, bad_value in (("exit_code", False), ("exit_code", 1), ("run", ""), ("evidence", "")):
            with self.subTest(field=field):
                row = self.report["checks"][2]
                saved = row[field]
                row[field] = bad_value
                with self.assertRaisesRegex(ValueError, "退出状态"):
                    self.check()
                row[field] = saved

    def test_author_cannot_review(self):
        self.report["review"]["actor"] = self.report["author"]
        with self.assertRaisesRegex(ValueError, "独立评审"):
            self.check()

    def test_review_on_old_tree(self):
        self.report["review"]["candidate"]["tree"] = "e" * 40
        with self.assertRaisesRegex(ValueError, "评审未绑定"):
            self.check()

    def test_cannot_select_empty_policy(self):
        self.policy["profiles"]["workflow"] = []
        with self.assertRaisesRegex(ValueError, "政策中必测项"):
            self.check()

    def test_duplicate_json_key(self):
        with self.assertRaisesRegex(ValueError, "重复字段"):
            json.loads('{"status":"not_run","status":"passed"}', object_pairs_hook=no_duplicate_keys)


if __name__ == "__main__":
    unittest.main()
