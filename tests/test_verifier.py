import unittest
from verifier import verify, run_tests
from history import save, load
from tempfile import TemporaryDirectory
from pathlib import Path

class VerificationTests(unittest.TestCase):
    def test_bad_candidate(self):
        r=verify('discount'); self.assertTrue(r['reference_valid']); self.assertFalse(r['candidate_valid']); self.assertEqual(r['runs']['candidate']['test_normal'],'fail')
    def test_good_candidate(self):
        r=verify('pagination'); self.assertTrue(r['candidate_valid']); self.assertEqual(r['runs']['baseline']['test_last_page'],'fail')
    def test_unknown(self):
        with self.assertRaises(ValueError): run_tests('../x','baseline')
    def test_history(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'history.db'; self.assertEqual(load(path),[]); save('verification',{'ok':True},path); self.assertEqual(load(path)[0]['payload'],{'ok':True})

    def test_password_validation(self):
        r = verify("password_validation")
        self.assertTrue(r["baseline_valid"])
        self.assertTrue(r["reference_valid"])
        self.assertFalse(r["candidate_valid"])
