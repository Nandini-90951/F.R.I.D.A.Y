import unittest
import importlib.util
import time
from unittest.mock import patch, MagicMock

# Dynamically load 'import sys.py' module
spec = importlib.util.spec_from_file_location("jarvis", "import sys.py")
jarvis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jarvis)

class TestJarvisPerformanceAndFunctionality(unittest.TestCase):

    def test_startup_import_time(self):
        """Measure startup/import time to ensure it imports in under 200 ms."""
        start_time = time.perf_counter()
        spec_test = importlib.util.spec_from_file_location("jarvis_perf", "import sys.py")
        mod_test = importlib.util.module_from_spec(spec_test)
        spec_test.loader.exec_module(mod_test)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        print(f"\nImport startup time: {elapsed_ms:.2f} ms")
        self.assertLess(elapsed_ms, 200, "Module import took longer than 200ms!")

    @patch.object(jarvis, 'speak')
    def test_execute_command_time(self, mock_speak):
        """Test time command execution."""
        res = jarvis.execute_command("time")
        self.assertTrue(res)
        mock_speak.assert_called()

    @patch.object(jarvis, 'speak')
    def test_execute_command_identity(self, mock_speak):
        """Test identity command execution."""
        res = jarvis.execute_command("who are you")
        self.assertTrue(res)
        mock_speak.assert_called_with(
            'I am Friday, your personal assistant. I can open websites, search the internet, check the weather, answer questions, and much more.'
        )

    @patch.object(jarvis, 'speak')
    def test_execute_command_stop(self, mock_speak):
        """Test shutdown command execution."""
        res = jarvis.execute_command("stop")
        self.assertFalse(res)
        mock_speak.assert_called_with("Friday is shutting down. Goodbye!")

if __name__ == '__main__':
    unittest.main()
