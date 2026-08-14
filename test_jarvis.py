import time
import unittest
from unittest.mock import patch, MagicMock
import importlib
import sys

# Measure the import duration of the optimized module
t0 = time.time()
assistant = importlib.import_module("import sys")
import_duration = time.time() - t0

class TestJarvis(unittest.TestCase):

    def test_import_performance(self):
        # Assert startup import time is extremely fast (under 0.25 seconds)
        print(f"\nOptimization benchmark: 'import sys.py' imported in {import_duration:.4f}s")
        self.assertLess(import_duration, 0.25, f"Startup took {import_duration:.4f}s, which is slower than 0.25s threshold!")

    @patch.object(assistant, 'speak')
    def test_wish_me(self, mock_speak):
        assistant.wishMe()
        mock_speak.assert_called()

    @patch.object(assistant, 'speak')
    def test_execute_command_shutdown(self, mock_speak):
        # "stop" should return False (shut down loop)
        result = assistant.execute_command("stop")
        self.assertFalse(result)
        mock_speak.assert_any_call("Friday is shutting down. Goodbye!")

    @patch.object(assistant, 'speak')
    def test_execute_command_none(self, mock_speak):
        result = assistant.execute_command("none")
        self.assertTrue(result)
        mock_speak.assert_not_called()

    @patch.object(assistant, 'speak')
    @patch('webbrowser.open_new_tab')
    def test_execute_command_open_google(self, mock_open_tab, mock_speak):
        result = assistant.execute_command("open google")
        self.assertTrue(result)
        mock_open_tab.assert_called_with("https://www.google.com")
        mock_speak.assert_any_call("Google is open now")

    @patch.object(assistant, 'speak')
    def test_execute_command_time(self, mock_speak):
        with patch('datetime.datetime') as mock_datetime:
            mock_datetime.now.return_value.strftime.return_value = "12:34:56"
            result = assistant.execute_command("time")
            self.assertTrue(result)
            mock_speak.assert_any_call("The time is 12:34:56")

    @patch.object(assistant, 'speak')
    def test_execute_command_who_are_you(self, mock_speak):
        result = assistant.execute_command("who are you")
        self.assertTrue(result)
        mock_speak.assert_called_with('I am Friday, your personal assistant. I can open websites, search the internet, check the weather, answer questions, and much more.')

    @patch.object(assistant, 'speak')
    def test_execute_command_wikipedia(self, mock_speak):
        mock_wiki = MagicMock()
        mock_wiki.summary.return_value = "Test Wikipedia Summary"

        # Inject mock wikipedia into sys.modules to mock dynamic lazy import
        with patch.dict('sys.modules', {'wikipedia': mock_wiki}):
            result = assistant.execute_command("wikipedia Python")
            self.assertTrue(result)
            mock_wiki.summary.assert_called_with("Python", sentences=2)
            mock_speak.assert_any_call("According to Wikipedia")
            mock_speak.assert_any_call("Test Wikipedia Summary")

    @patch.object(assistant, 'speak')
    def test_execute_command_wikipedia_exception(self, mock_speak):
        # Test error handling when wikipedia search fails
        mock_wiki = MagicMock()
        mock_wiki.summary.side_effect = Exception("Wikipedia error")
        with patch.dict('sys.modules', {'wikipedia': mock_wiki}):
            result = assistant.execute_command("wikipedia invalid_query_123")
            self.assertTrue(result)
            mock_speak.assert_any_call("Sorry, I couldn't find anything on Wikipedia.")

    @patch.object(assistant, 'speak')
    def test_execute_command_search(self, mock_speak):
        with patch('webbrowser.open_new_tab') as mock_open_tab:
            result = assistant.execute_command("search Python speed")
            self.assertTrue(result)
            mock_open_tab.assert_called_with("https://www.google.com/search?q=Python+speed")
            mock_speak.assert_any_call("Here are the Google search results for Python speed")

    @patch.object(assistant, 'speak')
    @patch.object(assistant, 'takeCommand')
    def test_execute_command_weather(self, mock_take_command, mock_speak):
        mock_take_command.return_value = "Paris"

        mock_requests = MagicMock()
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "cod": "200",
            "main": {"temp": 25.4, "humidity": 60},
            "weather": [{"description": "clear sky"}]
        }
        mock_requests.Session.return_value.get.return_value = mock_response

        with patch.dict('sys.modules', {'requests': mock_requests}):
            # Reset cached _session to force reconstruction/mock capture
            assistant._session = None
            result = assistant.execute_command("weather")
            self.assertTrue(result)
            mock_speak.assert_any_call("Temperature in Celsius is 25.4. Humidity is 60 percent. Weather description: clear sky")

if __name__ == '__main__':
    unittest.main()
