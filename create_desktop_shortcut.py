#!/usr/bin/env python3
"""
Installer Script to Create a J.A.R.V.I.S. Launcher Shortcut directly on the User's Desktop.
Detects operating systems (Windows, macOS, Linux) and creates double-clickable launchers.
"""

import os
import sys
import platform
import stat

def find_desktop_path():
    """Locates the Desktop folder for Windows, macOS, and Linux."""
    home = os.path.expanduser("~")

    # Standard desktop paths
    potential_desktops = [
        os.path.join(home, "Desktop"),
        os.path.join(home, "desktop"),
        os.path.join(home, "Schreibtisch"),  # German
        os.path.join(home, "Escritorio"),    # Spanish
        os.path.join(home, "Bureau"),        # French
    ]

    for path in potential_desktops:
        if os.path.exists(path) and os.path.isdir(path):
            return path

    # Default fallback
    return home

def create_launcher():
    desktop = find_desktop_path()
    current_dir = os.path.abspath(os.path.dirname(__file__))
    app_entry = os.path.join(current_dir, "import sys.py")
    system = platform.system()

    print(f"[*] Detected operating system: {system}")
    print(f"[*] Desktop location: {desktop}")

    if system == "Windows":
        shortcut_path = os.path.join(desktop, "JARVIS.bat")
        content = f"""@echo off
title J.A.R.V.I.S. System Core Launcher
cd /d "{current_dir}"
python "{app_entry}" --web
pause
"""
        with open(shortcut_path, "w") as f:
            f.write(content)
        print(f"[+] Windows Launcher created at: {shortcut_path}")
        return shortcut_path

    elif system == "Darwin":  # macOS
        shortcut_path = os.path.join(desktop, "JARVIS.command")
        content = f"""#!/bin/bash
title="J.A.R.V.I.S. Core"
cd "{current_dir}"
clear
echo "======================================================"
echo "    INITIALIZING J.A.R.V.I.S. DESKTOP INTERFACE       "
echo "======================================================"
python3 "import sys.py" --web
"""
        with open(shortcut_path, "w") as f:
            f.write(content)
        # Make the launcher script executable
        st = os.stat(shortcut_path)
        os.chmod(shortcut_path, st.st_mode | stat.S_IEXEC)
        print(f"[+] macOS Command Launcher created at: {shortcut_path}")
        return shortcut_path

    else:  # Linux & other Unix systems
        shortcut_path = os.path.join(desktop, "jarvis.desktop")
        content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=JARVIS Core
Comment=Just A Rather Very Intelligent System
Exec=python3 "{app_entry}" --web
Icon=utilities-terminal
Terminal=true
Categories=Utility;Development;
"""
        with open(shortcut_path, "w") as f:
            f.write(content)
        # Make executable
        st = os.stat(shortcut_path)
        os.chmod(shortcut_path, st.st_mode | stat.S_IEXEC)
        print(f"[+] Linux Desktop Entry created at: {shortcut_path}")
        return shortcut_path

if __name__ == "__main__":
    try:
        path = create_launcher()
        print(f"\n[SUCCESS] J.A.R.V.I.S. is fully set up. Click on the desktop shortcut to execute the interface!")
    except Exception as e:
        print(f"[ERROR] Could not build desktop launcher: {e}")
