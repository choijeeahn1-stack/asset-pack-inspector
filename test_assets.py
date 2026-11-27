import os
import tempfile
import unittest
import before
from after import AssetItem, MobileDemoPolicy, PackagerService, ReportWriter
class AssetPackerTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.after_path = os.path.join(self.tmpdir.name, "report.json")
        self.sample_dicts = [
            {"id": "A1", "name": "hero.png", "kind": "sprite", "size_kb": 300, "status": "ready"},
            {"id": "A2", "name": "bgm.wav", "kind": "audio", "size_kb": 512, "status": "ready"},
            {"id": "A3", "name": "lore.txt", "kind": "text", "size_kb": 120, "status": "draft"},
            {"id": "A4", "name": "boss.png", "kind": "sprite", "size_kb": 700, "status": "ready"},
        ]
        self.sample_items = [
            AssetItem("A1", "hero.png", "sprite", 300, "ready"),
            AssetItem("A2", "bgm.wav", "audio", 512, "ready"),
            AssetItem("A3", "lore.txt", "text", 120, "draft"),
            AssetItem("A4", "boss.png", "sprite", 700, "ready"),
        ]
    def tearDown(self):
        self.tmpdir.cleanup()
    def test_before_and_after_equivalence(self):
        b_ok, b_msg, b_res = before.run_package(self.sample_dicts, "web")
        service = PackagerService(ReportWriter(self.after_path))
        a_ok, a_msg, a_res = service.pack(self.sample_items, "web")
        self.assertTrue(b_ok and a_ok)
        self.assertEqual(b_msg, a_msg)
        self.assertEqual(b_res, a_res)
        self.assertEqual(service.writer.read(), a_res)
    def test_invalid_inputs(self):
        service = PackagerService(ReportWriter(self.after_path))
        ok_empty, _, res_empty = service.pack([], "web")
        self.assertFalse(ok_empty)
        self.assertIsNone(res_empty)
        bad_items = [AssetItem("X1", "bad.png", "sprite", -5, "ready")]
        ok_neg, _, res_neg = service.pack(bad_items, "web")
        self.assertFalse(ok_neg)
        self.assertIsNone(res_neg)
    def test_small_change_mobile_demo_policy(self):
        policies = {"mobile_demo": MobileDemoPolicy()}
        service = PackagerService(ReportWriter(self.after_path), policies=policies)
        ok, _, res = service.pack(self.sample_items, "mobile_demo")
        self.assertTrue(ok)
        self.assertEqual(res["included_ids"], [])
        reasons = {entry["id"]: entry["reason"] for entry in res["excluded"]}
        self.assertEqual(reasons["A1"], "exceeds_single_limit")
        self.assertEqual(reasons["A2"], "unsupported_kind")
        self.assertEqual(reasons["A3"], "draft_status")
if __name__ == "__main__":
    unittest.main()