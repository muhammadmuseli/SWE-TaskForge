import unittest
from task_design import validate_task

class TaskDesignTests(unittest.TestCase):
    def setUp(self):
        self.task = dict(title='Fix rounding', kind='bugfix', repository='https://github.com/example/project', base_commit='a'*40, problem='Incorrect rounding', expected_behavior='Round correctly', acceptance_criteria=['Expected value matches'], test_command='python -m pytest', fail_to_pass=['test_rounding'], pass_to_pass=['test_existing'])
    def test_complete(self):
        self.assertEqual(validate_task(self.task), [])
    def test_missing_problem(self):
        self.task['problem'] = ''
        self.assertTrue(any('problem' in e for e in validate_task(self.task)))
    def test_commit(self):
        self.task['base_commit'] = 'main'
        self.assertTrue(any('base_commit' in e for e in validate_task(self.task)))
    def test_overlapping_tests(self):
        self.task['pass_to_pass'] = self.task['fail_to_pass']
        self.assertTrue(any('overlap' in e for e in validate_task(self.task)))
    def test_repository(self):
        self.task['repository'] = 'https://github.com.evil.example/a/b'
        self.assertTrue(any('repository' in e for e in validate_task(self.task)))
