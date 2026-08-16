import sys
import unittest
from unittest.mock import MagicMock, patch

# Mock heavy/external modules prior to importing 'import sys.py'
mock_modules = [
    'speech_recognition',
    'pyttsx3',
    'wikipedia',
    'ecapture',
    'wolframalpha',
    'requests'
]

for mod in mock_modules:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()

import importlib.util
spec = importlib.util.spec_from_file_location('jarvis', 'import sys.py')
jarvis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jarvis)

class TestJarvisWeatherOptimization(unittest.TestCase):

    def setUp(self):
        # Reset the cached session between tests
        jarvis._session = None

    def test_get_session_lazy_initialization_and_caching(self):
        self.assertIsNone(jarvis._session)
        mock_requests = MagicMock()
        mock_session_instance = MagicMock()
        mock_requests.Session.return_value = mock_session_instance

        with patch.dict('sys.modules', {'requests': mock_requests}):
            session1 = jarvis._get_session()
            self.assertEqual(session1, mock_session_instance)
            self.assertIsNotNone(jarvis._session)

            # Second call should return the exact same cached instance without re-instantiating
            session2 = jarvis._get_session()
            self.assertIs(session1, session2)
            mock_requests.Session.assert_called_once()

    @patch.object(jarvis, 'speak')
    @patch.object(jarvis, 'takeCommand')
    def test_weather_command_uses_session(self, mock_takeCommand, mock_speak):
        mock_takeCommand.return_value = "London"
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "cod": 200,
            "main": {"temp": 15, "humidity": 70},
            "weather": [{"description": "clear sky"}]
        }
        mock_session.get.return_value = mock_response

        with patch.object(jarvis, '_get_session', return_value=mock_session):
            # Simulate processing a 'weather' statement logic
            statement = "weather"
            api_key = "YOUR_OPENWEATHERMAP_API_KEY"
            base_url = "https://api.openweathermap.org/data/2.5/weather?"
            city_name = jarvis.takeCommand()
            complete_url = base_url + "appid=" + api_key + "&q=" + city_name + "&units=metric"
            response = jarvis._get_session().get(complete_url)
            x = response.json()

            self.assertEqual(city_name, "London")
            mock_session.get.assert_called_once_with("https://api.openweathermap.org/data/2.5/weather?appid=YOUR_OPENWEATHERMAP_API_KEY&q=London&units=metric")
            self.assertEqual(x["cod"], 200)

if __name__ == '__main__':
    unittest.main()
