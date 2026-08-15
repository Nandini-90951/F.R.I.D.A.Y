import unittest
import importlib
import sys
import types
from unittest.mock import patch, MagicMock

class TestJarvisPerformanceAndFunctionality(unittest.TestCase):

    def setUp(self):
        # Dynamically load the module 'import sys.py'
        self.jarvis = importlib.import_module("import sys")

    def test_startup_time(self):
        import time
        t0 = time.perf_counter()
        importlib.reload(self.jarvis)
        t1 = time.perf_counter()
        elapsed_ms = (t1 - t0) * 1000
        # Startup time should be well below 200ms without top-level heavy imports
        self.assertLess(elapsed_ms, 200, f"Module import took too long: {elapsed_ms:.2f}ms")

    def test_execute_command_time(self):
        # Assert 'time' command executes without errors
        with patch.object(self.jarvis, 'speak') as mock_speak:
            res = self.jarvis.execute_command("time")
            self.assertTrue(res)
            mock_speak.assert_called()

    def test_execute_command_stop(self):
        # Assert exit/stop commands return False to break the loop
        with patch.object(self.jarvis, 'speak'):
            res = self.jarvis.execute_command("stop")
            self.assertFalse(res)

    def test_lazy_http_session(self):
        # Ensure HTTP session is created lazily and cached
        mock_requests = MagicMock()
        mock_session = MagicMock()
        mock_requests.Session.return_value = mock_session

        with patch.dict(sys.modules, {'requests': mock_requests}):
            # Reset cached session
            self.jarvis._requests_session = None
            sess1 = self.jarvis.get_http_session()
            sess2 = self.jarvis.get_http_session()
            self.assertEqual(sess1, sess2)
            mock_requests.Session.assert_called_once()

    def test_text_mode_takeCommand(self):
        # Test takeCommand under text mode input
        with patch('builtins.input', return_value='Hello Friday'):
            cmd = self.jarvis.takeCommand(text_mode=True)
            self.assertEqual(cmd, 'hello friday')

if __name__ == '__main__':
    unittest.main()
