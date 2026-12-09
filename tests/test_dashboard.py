"""Real Streamlit smoke tests, enabled when the dependency is installed."""
import importlib.util
import unittest
from pathlib import Path

HAS_STREAMLIT = importlib.util.find_spec('streamlit') is not None

@unittest.skipUnless(HAS_STREAMLIT, 'Streamlit not installed')
class DashboardTests(unittest.TestCase):
    def test_all_pages(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py'), default_timeout=30).run()
        for page, heading in [('Report comparison','Report comparator'), ('Task design','SWE Task Designer'), ('Verification lab','Reference solution verification'), ('History','Local evaluation history'), ('Repository workspace','Repository workspace'), ('Code analyzer','Python code analyzer')]:
            app.sidebar.radio[0].set_value(page).run()
            self.assertFalse(app.exception, page)
            self.assertIn(heading, [h.value for h in app.header])
            if page == 'Verification lab':
                app.selectbox[0].set_value('password_validation').run()
                app.button[0].click().run()
                self.assertFalse(app.exception)
                self.assertEqual([m.value for m in app.metric], ['PASS','PASS','FAIL'])
            if page == 'Code analyzer':
                app.button[0].click().run()
                self.assertFalse(app.exception)
