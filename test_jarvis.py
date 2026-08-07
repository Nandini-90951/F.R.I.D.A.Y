import sys
import os
import datetime
import importlib.util
from unittest.mock import MagicMock, patch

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
