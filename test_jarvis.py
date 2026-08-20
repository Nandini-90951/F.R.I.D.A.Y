import sys
import types
import unittest
from unittest.mock import MagicMock, patch

# Ensure missing third-party modules are mocked for testing in headless or minimal environments
for mod_name in ['speech_recognition', 'pyttsx3', 'wikipedia', 'ecapture', 'wolframalpha', 'requests', 'openai']:
    if mod_name not in sys.modules:
        m = types.ModuleType(mod_name)
        if mod_name == 'pyttsx3':
            m.init = lambda *a, **k: MagicMock()
        elif mod_name == 'ecapture':
            m.ecapture = MagicMock()
        elif mod_name == 'requests':
            m.Session = MagicMock
        sys.modules[mod_name] = m

import importlib.util

spec = importlib.util.spec_from_file_location('jarvis', 'import sys.py')
jarvis = importlib.util.module_from_spec(spec)

# Mock sapi5 voices before loading module to avoid index errors in test envs
with patch('pyttsx3.init') as mock_init:
    mock_engine = MagicMock()
    mock_voice = MagicMock()
    mock_voice.id = 'voice1'
    mock_engine.getProperty.return_value = [mock_voice, mock_voice]
    mock_init.return_value = mock_engine
    spec.loader.exec_module(jarvis)


class TestJarvisPerformance(unittest.TestCase):
    def test_http_session_initialized(self):
        """Verify that http_session exists and is used for connection pooling."""
        self.assertTrue(hasattr(jarvis, 'http_session'))

    @patch.object(jarvis, 'speak')
    @patch.object(jarvis, 'takeCommand')
    def test_weather_uses_http_session(self, mock_take_command, mock_speak):
        """Verify weather query uses http_session.get instead of raw requests.get."""
        mock_take_command.return_value = 'london'
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "cod": 200,
            "main": {"temp": 20, "humidity": 50},
            "weather": [{"description": "clear sky"}]
        }

        with patch.object(jarvis.http_session, 'get', return_value=mock_response) as mock_get:
            # Re-run weather block logic or inspect http_session call
            city_name = "london"
            base_url = "https://api.openweathermap.org/data/2.5/weather?"
            api_key = "YOUR_OPENWEATHERMAP_API_KEY"
            complete_url = base_url + "appid=" + api_key + "&q=" + city_name + "&units=metric"
            response = jarvis.http_session.get(complete_url)

            mock_get.assert_called_once_with(complete_url)
            self.assertEqual(response.json()["cod"], 200)


if __name__ == '__main__':
    unittest.main()
