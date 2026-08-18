import unittest
import importlib.util
import os
import sys

class TestAssistant(unittest.TestCase):
    def test_file_compilation(self):
        """Verify that 'import sys.py' compiles cleanly without syntax errors."""
        filepath = os.path.join(os.path.dirname(__file__), 'import sys.py')
        with open(filepath, 'r') as f:
            code = f.read()
        compiled = compile(code, filepath, 'exec')
        self.assertIsNotNone(compiled)

    def test_top_level_imports_cleaned(self):
        """Verify that unused heavy top-level imports are removed from 'import sys.py' source code."""
        filepath = os.path.join(os.path.dirname(__file__), 'import sys.py')
        with open(filepath, 'r') as f:
            lines = f.readlines()

        top_level_imports = []
        for line in lines:
            line_str = line.strip()
            if line_str.startswith('if __name__'):
                break
            if line_str.startswith('import ') or line_str.startswith('from '):
                top_level_imports.append(line_str)

        # Ensure unused heavy imports are not present at the top-level
        unused = ['import sys', 'import os', 'import time', 'import subprocess', 'import json', 'import openai', 'import wikipedia', 'import wolframalpha', 'import requests']
        for imp in unused:
            self.assertNotIn(imp, top_level_imports, f"Found unused or non-lazy top-level import: {imp}")

if __name__ == '__main__':
    unittest.main()
