"""
Unit and integration tests for J.A.R.V.I.S. program features.
Tests voice fallbacks, custom processing statements, notes logs, diagnostics, and protocols.
"""

import os
import pytest
import jarvis

def test_config_load():
    config = jarvis.load_config()
    assert config is not None
    assert "name" in config

def test_note_operations():
    # Make sure we start with a clean state
    if os.path.exists(jarvis.NOTES_FILE):
        os.remove(jarvis.NOTES_FILE)

    # Test saving notes
    jarvis.save_note("Testing new repulsor flight controls.")
    assert os.path.exists(jarvis.NOTES_FILE)

    # Test notes loaded correctly
    with open(jarvis.NOTES_FILE, "r") as f:
        import json
        notes = json.load(f)
    assert len(notes) == 1
    assert notes[0]["content"] == "Testing new repulsor flight controls."

    # Test clear notes
    jarvis.clear_notes()
    assert not os.path.exists(jarvis.NOTES_FILE)

def test_process_statement_exit():
    # True means keep running, False means exit
    assert jarvis.process_statement("stop") is False
    assert jarvis.process_statement("shutdown") is False
    assert jarvis.process_statement("power down") is False

def test_identity_queries(capsys):
    jarvis.process_statement("who are you")
    captured = capsys.readouterr()
    assert "J.A.R.V.I.S." in captured.out or "JARVIS" in captured.out

def test_protocol_handling(capsys):
    jarvis.process_statement("initiate house party protocol")
    captured = capsys.readouterr()
    assert "House Party Protocol initiated" in captured.out
    assert "Mark V" in captured.out
