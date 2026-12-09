import unittest
from analyzer import analyze

class AnalyzerTests(unittest.TestCase):
    def test_indent(self):
        self.assertEqual(analyze('def f():\nreturn 1')[0]['kind'], 'IndentationError')
    def test_syntax(self):
        self.assertEqual(analyze('if True\n    pass')[0]['line'], 1)
    def test_undefined(self):
        self.assertEqual(analyze('def f():\n    return missing')[0]['line'], 2)
    def test_valid(self):
        self.assertEqual(analyze('import math\ndef f(x):\n    return math.sqrt(x)'), [])
    def test_no_execution(self):
        self.assertEqual(analyze('raise RuntimeError("never executed")'), [])
    def test_bare(self):
        self.assertEqual(analyze('try:\n    pass\nexcept:\n    pass')[0]['kind'], 'Bare except')
    def test_languages(self):
        self.assertIn('تعذر', analyze('if True', 'العربية')[0]['reason'])
        self.assertIn('Python konnte', analyze('if True', 'Deutsch')[0]['reason'])
    def test_limit(self):
        with self.assertRaises(ValueError): analyze(' '*100001)
