import sys
import os
import importlib.util
from unittest import mock
import unittest

# Dynamically mock any heavy external dependencies that are not installed
# to ensure the test suite runs successfully in headless/CI environments.
mock_modules = [
    'pyttsx3',
    'speech_recognition',
    'wikipedia',
    'webbrowser',
    'ecapture',
    'wolframalpha',
    'requests',
    'openai'
]

for mod_name in mock_modules:
    if mod_name not in sys.modules:
        sys.modules[mod_name] = mock.MagicMock()

# Now, dynamically load 'import sys.py' using importlib
spec = importlib.util.spec_from_file_location("jarvis", "import sys.py")
jarvis = importlib.util.module_from_spec(spec)
sys.modules["jarvis"] = jarvis
spec.loader.exec_module(jarvis)

class TestJarvisPerformanceAndFunctionality(unittest.TestCase):

    def setUp(self):
        # Reset any global states
        jarvis._engine = None
        jarvis._recognizer = None
        jarvis._microphone = None
        jarvis._session = None
        jarvis.TEXT_MODE = True  # Default to text mode for test environment
        # Reset mock call counts/history for all mocked modules between tests
        for mod_name in mock_modules:
            sys.modules[mod_name].reset_mock()

    def test_lazy_engine_initialization(self):
        """Test that the speech engine is lazily initialized and cached."""
        mock_pyttsx3 = sys.modules['pyttsx3']
        mock_engine_instance = mock.MagicMock()
        mock_pyttsx3.init.return_value = mock_engine_instance
        mock_engine_instance.getProperty.return_value = []

        # Initially _engine should be None
        self.assertIsNone(jarvis._engine)

        # Call init_engine
        engine = jarvis.init_engine()
        self.assertIsNotNone(engine)
        self.assertEqual(jarvis._engine, engine)
        mock_pyttsx3.init.assert_called_once()

        # Subsequent calls should return the cached engine without calling pyttsx3.init again
        engine_second = jarvis.init_engine()
        self.assertEqual(engine, engine_second)
        mock_pyttsx3.init.assert_called_once()

    def test_lazy_http_session_connection_pooling(self):
        """Test that get_session lazily creates and caches a requests.Session instance."""
        mock_requests = sys.modules['requests']
        mock_session_instance = mock.MagicMock()
        mock_requests.Session.return_value = mock_session_instance

        # Initially _session should be None
        self.assertIsNone(jarvis._session)

        # Call get_session
        session = jarvis.get_session()
        self.assertIsNotNone(session)
        self.assertEqual(jarvis._session, session)
        mock_requests.Session.assert_called_once()

        # Subsequent calls return the cached session
        session_second = jarvis.get_session()
        self.assertEqual(session, session_second)
        mock_requests.Session.assert_called_once()

    def test_lazy_speech_recognition_caching(self):
        """Test that Speech Recognition recognizer and microphone are cached."""
        mock_sr = sys.modules['speech_recognition']
        mock_rec = mock.MagicMock()
        mock_mic = mock.MagicMock()
        mock_sr.Recognizer.return_value = mock_rec
        mock_sr.Microphone.return_value = mock_mic

        # Initially cached values should be None
        self.assertIsNone(jarvis._recognizer)
        self.assertIsNone(jarvis._microphone)

        # Retrieve speech recognition objects
        sr_mod, rec, mic = jarvis.get_speech_recognition()
        self.assertEqual(sr_mod, mock_sr)
        self.assertEqual(rec, mock_rec)
        self.assertEqual(mic, mock_mic)
        mock_sr.Recognizer.assert_called_once()
        mock_sr.Microphone.assert_called_once()

        # Second call uses cached versions
        _, rec2, mic2 = jarvis.get_speech_recognition()
        self.assertEqual(rec, rec2)
        self.assertEqual(mic, mic2)
        mock_sr.Recognizer.assert_called_once()
        mock_sr.Microphone.assert_called_once()

    def test_execute_command_stop(self):
        """Test that 'stop' or 'good bye' exits the command loop."""
        with mock.patch.object(jarvis, 'speak') as mock_speak:
            res1 = jarvis.execute_command("stop")
            self.assertFalse(res1)
            mock_speak.assert_called_with("Friday is shutting down. Goodbye!")

            res2 = jarvis.execute_command("good bye")
            self.assertFalse(res2)

    def test_execute_command_time(self):
        """Test the 'time' command output."""
        with mock.patch.object(jarvis, 'speak') as mock_speak:
            res = jarvis.execute_command("what is the time")
            self.assertTrue(res)
            mock_speak.assert_called_once()
            self.assertTrue("The time is" in mock_speak.call_args[0][0])

    def test_execute_command_webbrowser_open(self):
        """Test that webbrowser commands open the expected web page."""
        mock_web = sys.modules['webbrowser']
        with mock.patch.object(jarvis, 'speak') as mock_speak:
            res = jarvis.execute_command("open youtube")
            self.assertTrue(res)
            mock_web.open_new_tab.assert_called_with("https://www.youtube.com")
            mock_speak.assert_called_with("YouTube is open now")

    def test_execute_command_wikipedia_search(self):
        """Test Wikipedia searching logic."""
        mock_wiki = sys.modules['wikipedia']
        mock_wiki.summary.return_value = "Einstein was a physicist."

        with mock.patch.object(jarvis, 'speak') as mock_speak:
            res = jarvis.execute_command("search wikipedia for einstein")
            self.assertTrue(res)
            mock_wiki.summary.assert_called_with("search  for einstein", sentences=2)
            mock_speak.assert_any_call("According to Wikipedia")
            mock_speak.assert_any_call("Einstein was a physicist.")

    def test_execute_command_google_search(self):
        """Test Google search functionality."""
        mock_web = sys.modules['webbrowser']
        with mock.patch.object(jarvis, 'speak') as mock_speak:
            res = jarvis.execute_command("search space x")
            self.assertTrue(res)
            mock_web.open_new_tab.assert_called_with("https://www.google.com/search?q=space+x")
            mock_speak.assert_called_with("Here are the Google search results for space x")

    def test_execute_command_weather(self):
        """Test OpenWeatherMap queries."""
        mock_requests = sys.modules['requests']
        mock_session = mock.MagicMock()
        mock_requests.Session.return_value = mock_session

        mock_response = mock.MagicMock()
        mock_response.json.return_value = {
            "cod": 200,
            "main": {"temp": 22.5, "humidity": 60},
            "weather": [{"description": "clear sky"}]
        }
        mock_session.get.return_value = mock_response

        with mock.patch.object(jarvis, 'takeCommand', return_value="Paris"):
            with mock.patch.object(jarvis, 'speak') as mock_speak:
                res = jarvis.execute_command("weather")
                self.assertTrue(res)
                mock_speak.assert_any_call("Which city should I check the weather for?")
                mock_speak.assert_any_call(
                    "Temperature in Celsius is 22.5. Humidity is 60 percent. Weather description: clear sky"
                )

if __name__ == '__main__':
    unittest.main()
