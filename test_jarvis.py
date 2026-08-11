import sys
import unittest
from unittest.mock import MagicMock, patch

# Ensure speech_recognition is mocked in sys.modules if not installed,
# so the assistant doesn't complain or fail to load.
mock_sr = MagicMock()
sys.modules['speech_recognition'] = mock_sr

# Mock pyttsx3 as well so we don't try to access audio drivers in headless CI
mock_pyttsx3 = MagicMock()
sys.modules['pyttsx3'] = mock_pyttsx3

# Mock other third-party libraries that might not be installed
mock_wikipedia = MagicMock()
sys.modules['wikipedia'] = mock_wikipedia

mock_wolframalpha = MagicMock()
sys.modules['wolframalpha'] = mock_wolframalpha

mock_requests = MagicMock()
sys.modules['requests'] = mock_requests

mock_ecapture = MagicMock()
sys.modules['ecapture'] = mock_ecapture
sys.modules['ecapture.ecapture'] = mock_ecapture

import importlib
# Dynamically load the assistant module
jarvis = importlib.import_module("import sys")

class TestJarvis(unittest.TestCase):

    def setUp(self):
        # Force text mode for tests to prevent audio capture or pyttsx3 init attempts
        jarvis.TEXT_MODE = True
        # Reset mocked calls
        mock_sr.reset_mock()
        mock_pyttsx3.reset_mock()
        mock_wikipedia.reset_mock()
        mock_wolframalpha.reset_mock()
        mock_requests.reset_mock()
        mock_ecapture.reset_mock()

    @patch.object(jarvis, 'open_browser')
    @patch.object(jarvis, 'speak')
    def test_open_youtube(self, mock_speak, mock_open_browser):
        result = jarvis.execute_command("open youtube")
        self.assertTrue(result)
        mock_open_browser.assert_called_once_with("https://www.youtube.com")
        mock_speak.assert_any_call("YouTube is open now")

    @patch.object(jarvis, 'open_browser')
    @patch.object(jarvis, 'speak')
    def test_open_google(self, mock_speak, mock_open_browser):
        result = jarvis.execute_command("open google")
        self.assertTrue(result)
        mock_open_browser.assert_called_once_with("https://www.google.com")
        mock_speak.assert_any_call("Google is open now")

    @patch.object(jarvis, 'speak')
    def test_time_command(self, mock_speak):
        result = jarvis.execute_command("time")
        self.assertTrue(result)
        # Verify speak was called with some string containing "time"
        self.assertTrue(any("time" in call[0][0].lower() for call in mock_speak.call_args_list))

    @patch.object(jarvis, 'speak')
    def test_stop_commands(self, mock_speak):
        for stop_cmd in ["stop", "good bye", "ok bye"]:
            mock_speak.reset_mock()
            result = jarvis.execute_command(stop_cmd)
            self.assertFalse(result)
            mock_speak.assert_called_once_with("Friday is shutting down. Goodbye!")

    @patch.object(jarvis, 'speak')
    def test_wikipedia_command(self, mock_speak):
        mock_wikipedia.summary.return_value = "Friday is an assistant."
        result = jarvis.execute_command("search on wikipedia for Friday")
        self.assertTrue(result)
        mock_wikipedia.summary.assert_called_once()
        mock_speak.assert_any_call("Friday is an assistant.")

    @patch.object(jarvis, 'open_browser')
    @patch.object(jarvis, 'speak')
    def test_google_search(self, mock_speak, mock_open_browser):
        result = jarvis.execute_command("search python programming")
        self.assertTrue(result)
        mock_open_browser.assert_called_once_with("https://www.google.com/search?q=python+programming")
        mock_speak.assert_any_call("Here are the Google search results for python programming")

    @patch.object(jarvis, 'speak')
    def test_who_are_you(self, mock_speak):
        result = jarvis.execute_command("who are you")
        self.assertTrue(result)
        mock_speak.assert_called_once_with('I am Friday, your personal assistant. I can open websites, search the internet, check the weather, answer questions, and much more.')

    @patch.object(jarvis, 'get_http_session')
    @patch.object(jarvis, 'takeCommand')
    @patch.object(jarvis, 'speak')
    def test_weather_command(self, mock_speak, mock_take_command, mock_get_http_session):
        # Setup mock city name
        mock_take_command.return_value = "London"

        # Setup mock requests Session and response
        mock_session_instance = MagicMock()
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "cod": "200",
            "main": {
                "temp": 15.5,
                "humidity": 80
            },
            "weather": [
                {"description": "scattered clouds"}
            ]
        }
        mock_session_instance.get.return_value = mock_response
        mock_get_http_session.return_value = mock_session_instance

        result = jarvis.execute_command("weather info")
        self.assertTrue(result)
        mock_take_command.assert_called_once()
        mock_get_http_session.assert_called_once()
        mock_speak.assert_any_call("Temperature in Celsius is 15.5. Humidity is 80 percent. Weather description: scattered clouds")

if __name__ == '__main__':
    unittest.main()
