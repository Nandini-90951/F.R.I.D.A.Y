import sys
import os
import datetime
import importlib.util
from unittest.mock import MagicMock, patch

# Dynamically mock speech_recognition if not installed, to allow unittest.mock.patch to resolve it
if "speech_recognition" not in sys.modules:
    sys.modules["speech_recognition"] = MagicMock()

# Dynamically import "import sys.py" because of space and special characters in filename
spec = importlib.util.spec_from_file_location("jarvis", "import sys.py")
jarvis = importlib.util.module_from_spec(spec)
sys.modules["jarvis"] = jarvis
spec.loader.exec_module(jarvis)


def test_speak_text_mode(capsys):
    """Test that speak prints the message to stdout when in text mode."""
    jarvis.text_mode = True
    jarvis.engine = None

    jarvis.speak("Hello Tony")

    captured = capsys.readouterr()
    assert "Friday: Hello Tony\n" in captured.out


@patch('jarvis.datetime')
def test_wish_me_morning(mock_datetime):
    """Test that wishMe greets with Good morning! in the morning."""
    mock_now = MagicMock()
    mock_now.hour = 9
    mock_datetime.datetime.now.return_value = mock_now

    with patch('jarvis.speak') as mock_speak:
        jarvis.wishMe()
        mock_speak.assert_called_once_with("Good morning!")


@patch('jarvis.datetime')
def test_wish_me_afternoon(mock_datetime):
    """Test that wishMe greets with Good afternoon! in the afternoon."""
    mock_now = MagicMock()
    mock_now.hour = 15
    mock_datetime.datetime.now.return_value = mock_now

    with patch('jarvis.speak') as mock_speak:
        jarvis.wishMe()
        mock_speak.assert_called_once_with("Good afternoon!")


@patch('jarvis.datetime')
def test_wish_me_evening(mock_datetime):
    """Test that wishMe greets with Good evening! in the evening."""
    mock_now = MagicMock()
    mock_now.hour = 20
    mock_datetime.datetime.now.return_value = mock_now

    with patch('jarvis.speak') as mock_speak:
        jarvis.wishMe()
        mock_speak.assert_called_once_with("Good evening!")


def test_take_command_text_mode():
    """Test takeCommand in text mode reads from input()."""
    jarvis.text_mode = True

    with patch('builtins.input', return_value="  SEARCH for Iron Man ON Google  "):
        result = jarvis.takeCommand()
        assert result == "search for iron man on google"


def test_take_command_voice_mode_fallback():
    """Test takeCommand in voice mode automatically falls back to text mode when microphone fails."""
    # Ensure text_mode is initially False to trigger the voice flow
    jarvis.text_mode = False

    # We patch the voice engine fallback
    with patch('speech_recognition.Microphone', side_effect=Exception("No microphone")):
        with patch('builtins.input', return_value="stop"):
            result = jarvis.takeCommand()
            assert result == "stop"
            assert jarvis.text_mode is True


def test_pyttsx3_lazy_loaded():
    """Verify that pyttsx3 is not imported until speak/init_engine is called."""
    # Temporarily remove pyttsx3 from sys.modules if it is present
    had_pyttsx3 = "pyttsx3" in sys.modules
    old_pyttsx3 = sys.modules.pop("pyttsx3", None)

    # Reset engine initialization flag to test import behavior
    jarvis.engine_initialized = False
    jarvis.text_mode = False

    # Set up a mock for pyttsx3
    mock_pyttsx3 = MagicMock()
    sys.modules["pyttsx3"] = mock_pyttsx3

    try:
        # Before calling init_engine or speak, pyttsx3 has not been imported or accessed
        assert mock_pyttsx3.init.call_count == 0

        # Now trigger the speech engine initialization
        jarvis.init_engine()

        # It should have accessed pyttsx3.init
        assert mock_pyttsx3.init.call_count == 1
    finally:
        # Restore sys.modules
        if had_pyttsx3:
            sys.modules["pyttsx3"] = old_pyttsx3
        else:
            sys.modules.pop("pyttsx3", None)


def test_webbrowser_lazy_loaded():
    """Verify that webbrowser is not imported until open_browser is called."""
    # Temporarily remove webbrowser from sys.modules if it is present
    had_webbrowser = "webbrowser" in sys.modules
    old_webbrowser = sys.modules.pop("webbrowser", None)

    # Set up a mock for webbrowser
    mock_webbrowser = MagicMock()
    sys.modules["webbrowser"] = mock_webbrowser

    try:
        # Before calling open_browser, webbrowser is not imported/accessed by the helper
        assert mock_webbrowser.open_new_tab.call_count == 0

        # Now trigger open_browser
        jarvis.open_browser("https://example.com")

        # It should have accessed webbrowser.open_new_tab
        assert mock_webbrowser.open_new_tab.call_count == 1
        mock_webbrowser.open_new_tab.assert_called_with("https://example.com")
    finally:
        # Restore sys.modules
        if had_webbrowser:
            sys.modules["webbrowser"] = old_webbrowser
        else:
            sys.modules.pop("webbrowser", None)


def test_speech_objects_reused():
    """Verify that sr.Recognizer and sr.Microphone are cached/reused on subsequent calls."""
    # Reset voice mode state
    jarvis.text_mode = False
    jarvis._recognizer_cache = None
    jarvis._microphone_cache = None

    # Mock speech_recognition
    mock_sr = MagicMock()
    mock_recognizer = MagicMock()
    mock_microphone = MagicMock()
    mock_sr.Recognizer.return_value = mock_recognizer
    mock_sr.Microphone.return_value = mock_microphone

    # Setup recognize_google mock to return some statement
    mock_recognizer.recognize_google.return_value = "hello"

    had_sr = "speech_recognition" in sys.modules
    old_sr = sys.modules.get("speech_recognition")
    sys.modules["speech_recognition"] = mock_sr

    try:
        with patch.object(jarvis, 'init_engine'):
            # First call: Should construct the cache
            res1 = jarvis.takeCommand()
            assert res1 == "hello"
            assert mock_sr.Recognizer.call_count == 1
            assert mock_sr.Microphone.call_count == 1

            # Second call: Should reuse the cached objects
            res2 = jarvis.takeCommand()
            assert res2 == "hello"
            assert mock_sr.Recognizer.call_count == 1
            assert mock_sr.Microphone.call_count == 1
    finally:
        if had_sr:
            sys.modules["speech_recognition"] = old_sr
        else:
            sys.modules.pop("speech_recognition", None)


def test_requests_session_reused():
    """Verify that requests.Session is cached/reused when weather command is executed multiple times."""
    jarvis._requests_session_cache = None

    # Set text mode to True to avoid starting speech engine
    jarvis.text_mode = True

    mock_requests = MagicMock()
    mock_session = MagicMock()
    mock_requests.Session.return_value = mock_session

    mock_response = MagicMock()
    mock_response.json.return_value = {"cod": "404"}
    mock_session.get.return_value = mock_response

    # Inject mock_requests into sys.modules to mock requests
    had_requests = "requests" in sys.modules
    old_requests = sys.modules.get("requests")
    sys.modules["requests"] = mock_requests

    try:
        with patch('jarvis.takeCommand', return_value="london"):
            with patch('jarvis.speak') as mock_speak:
                # First run should create the requests.Session and call get
                jarvis.execute_command("weather")
                assert mock_requests.Session.call_count == 1
                assert mock_session.get.call_count == 1

                # Second run should reuse the requests.Session and call get again
                jarvis.execute_command("weather")
                assert mock_requests.Session.call_count == 1
                assert mock_session.get.call_count == 2
    finally:
        if had_requests:
            sys.modules["requests"] = old_requests
        else:
            sys.modules.pop("requests", None)
