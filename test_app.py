"""
Unit and integration tests for Flask web services and installer utility scripts.
"""

import pytest
import os
import json
import jarvis_app
import create_desktop_shortcut

@pytest.fixture
def client():
    jarvis_app.app.config["TESTING"] = True
    with jarvis_app.app.test_client() as client:
        yield client

def test_home_route(client):
    rv = client.get("/")
    assert rv.status_code == 200
    assert b"J.A.R.V.I.S." in rv.data

def test_api_diagnostics(client):
    rv = client.get("/api/diagnostics")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert "cpu" in data
    assert "ram" in data
    assert "threats" in data

def test_api_command(client):
    rv = client.post("/api/command", json={"statement": "who are you"})
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert "message" in data
    assert "diagnostics" in data

def test_find_desktop_path():
    desktop = create_desktop_shortcut.find_desktop_path()
    assert os.path.exists(desktop)
    assert os.path.isdir(desktop)
