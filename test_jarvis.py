import unittest
import importlib.util
import sys
from unittest.mock import MagicMock

# Mock missing modules before loading import sys.py
for mod in ['speech_recognition', 'pyttsx3', 'wikipedia', 'ecapture', 'wolframalpha', 'requests', 'openai']:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()

spec = importlib.util.spec_from_file_location('jarvis', 'import sys.py')
jarvis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jarvis)

class TestJarvis(unittest.TestCase):
    def test_module_imports(self):
        self.assertTrue(hasattr(jarvis, 'wishMe'))
        self.assertTrue(hasattr(jarvis, 'takeCommand'))

if __name__ == '__main__':
    unittest.main()
