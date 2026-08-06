#!/usr/bin/env python3
"""
Flask-based J.A.R.V.I.S. API Server & Desktop Web UI
"""

import sys
import os
import platform
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import jarvis

try:
    import psutil
except ImportError:
    psutil = None

# Ensure absolute template directory mapping to avoid path resolving issues
current_dir = os.path.dirname(os.path.abspath(__file__))
templates_dir = os.path.join(current_dir, "templates")

app = Flask(__name__, template_folder=templates_dir)
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/diagnostics", methods=["GET"])
def diagnostics():
    cpu = "Nominal"
    ram = "Nominal"
    threats = 0
    if psutil:
        try:
            cpu = f"{psutil.cpu_percent(interval=0.1)}%"
            memory = psutil.virtual_memory()
            ram = f"{memory.percent}% used"
        except Exception:
            pass
    return jsonify({
        "cpu": cpu,
        "ram": ram,
        "threats": threats,
        "os": f"{platform.system()} {platform.release()}"
    })

@app.route("/api/command", methods=["POST"])
def command():
    data = request.json or {}
    statement = data.get("statement", "").strip()
    if not statement:
        return jsonify({"message": "I didn't receive a valid command sequence, Sir."})

    # Intercept output to return as response
    # Redirect standard stdout to capture Jarvis speaks
    import io
    old_stdout = sys.stdout
    new_stdout = io.StringIO()
    sys.stdout = new_stdout

    try:
        # Check standard interactive flow
        jarvis.process_statement(statement)
        output = new_stdout.getvalue()
    finally:
        sys.stdout = old_stdout

    # Clean output from [JARVIS] prefixes
    cleaned_message = []
    for line in output.split("\n"):
        if "[JARVIS] >>>" in line:
            cleaned_message.append(line.replace("[JARVIS] >>>", "").strip())
        elif line.strip():
            cleaned_message.append(line.strip())

    final_msg = "\n".join(cleaned_message) if cleaned_message else f"Protocol updated, Sir. Action performed for: {statement}"

    # Pack current system status along with command output
    cpu = "Nominal"
    ram = "Nominal"
    if psutil:
        try:
            cpu = f"{psutil.cpu_percent()}%"
            ram = f"{psutil.virtual_memory().percent}% used"
        except Exception:
            pass

    return jsonify({
        "message": final_msg,
        "diagnostics": {
            "cpu": cpu,
            "ram": ram,
            "threats": 0
        }
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[*] Deploying J.A.R.V.I.S. Desktop Server on http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=False)
