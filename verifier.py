"""Deterministic verification of bundled, trusted Python examples only."""
import importlib.util
import json
from pathlib import Path
import unittest
import sys
import io
from datetime import datetime, timezone

ROOT = Path(__file__).parent
CASES = {
    'discount': {'fail_to_pass': ['test_cap'], 'pass_to_pass': ['test_normal', 'test_zero']},
    'pagination': {'fail_to_pass': ['test_last_page'], 'pass_to_pass': ['test_first_page', 'test_empty']},
}
CASES['password_validation'] = {'fail_to_pass': ['test_missing_number', 'test_missing_uppercase', 'test_missing_lowercase', 'test_contains_spaces'], 'pass_to_pass': ['test_valid_password', 'test_short_password']}
VERSIONS = ('baseline', 'reference', 'candidate')

def run_tests(case, version):
    if case not in CASES or version not in VERSIONS:
        raise ValueError('Only bundled examples are executable')
    path = ROOT / 'lab' / case / (version + '.py')
    spec = importlib.util.spec_from_file_location('fixture', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    test_spec = importlib.util.spec_from_file_location('fixture_tests', ROOT / 'lab' / case / 'checks.py')
    checks = importlib.util.module_from_spec(test_spec)
    test_spec.loader.exec_module(checks)
    results = {}
    for name in CASES[case]['fail_to_pass'] + CASES[case]['pass_to_pass']:
        test = unittest.FunctionTestCase(lambda name=name: getattr(checks, name)(module))
        outcome = unittest.TestResult(); test.run(outcome)
        results[name] = 'pass' if outcome.wasSuccessful() else ('error' if outcome.errors else 'fail')
    return results

def verify(case):
    runs = {version: run_tests(case, version) for version in VERSIONS}
    f, p = CASES[case]['fail_to_pass'], CASES[case]['pass_to_pass']
    baseline_valid = all(runs['baseline'][n]=='fail' for n in f) and all(runs['baseline'][n]=='pass' for n in p)
    def valid(version): return all(x=='pass' for x in runs[version].values())
    return {'case':case, 'timestamp':datetime.now(timezone.utc).isoformat(), 'runs':runs,
            'baseline_valid':baseline_valid, 'reference_valid':baseline_valid and valid('reference'),
            'candidate_valid':baseline_valid and valid('reference') and valid('candidate'),
            'provenance':'Bundled synthetic task, not a model benchmark'}

if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1] if len(sys.argv)>1 else 'discount'), indent=2))
