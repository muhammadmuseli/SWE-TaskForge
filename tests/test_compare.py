import json
import tempfile
import unittest
from pathlib import Path
from compare import compare, load_report


def report(submitted, resolved=(), errors=()):
    return dict(submitted_ids=set(submitted), resolved_ids=set(resolved), error_ids=set(errors), infra_failure_ids=set(), ambiguous_failure_ids=set())

class CompareTests(unittest.TestCase):
    def test_transitions(self):
        r = compare(report('abcd', 'ab'), report('abcd', 'ac'))
        self.assertEqual(r['improved'], ['c'])
        self.assertEqual(r['regressed'], ['b'])
        self.assertEqual(r['both_resolved'], ['a'])
        self.assertEqual(r['neither_resolved'], ['d'])
        self.assertEqual(r['candidate_rate'], .5)

    def test_exclusion(self):
        r = compare(report('ab', 'a'), report('ab', 'b', 'a'))
        self.assertEqual(r['excluded_uncertain'], ['a'])
        self.assertEqual(r['regressed'], [])
        self.assertEqual(r['candidate_rate'], 1)

    def test_no_overlap(self):
        r = compare(report('a'), report('b'))
        self.assertIsNone(r['baseline_rate'])
        self.assertEqual(r['baseline_only'], ['a'])

    def test_invalid_report(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'r.json'
            p.write_text(json.dumps({'schema_version': 2}), encoding='utf-8')
            with self.assertRaises(ValueError):
                load_report(p)

    def test_examples(self):
        root = Path(__file__).resolve().parents[1] / 'examples'
        r = compare(load_report(root / 'baseline.json'), load_report(root / 'candidate.json'))
        self.assertEqual(r['improved'], ['demo-2'])
        self.assertEqual(r['regressed'], ['demo-1'])
