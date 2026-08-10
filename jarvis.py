#!/usr/bin/env python3
"""
J.A.R.V.I.S. / F.R.I.D.A.Y. - Extremely Functional Personal Assistant
Inspired by Tony Stark's AI in Iron Man.
Supports interactive CLI (Text mode), Speech (Voice mode), and Web Desktop interfaces.
"""

import sys
import os
import time
import datetime
import json
import webbrowser
import subprocess
import platform
import random

# Optional imports with robust try-except fallbacks
try:
    import psutil
except ImportError:
    psutil = None

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    import wikipedia
except ImportError:
    wikipedia = None

try:
    import wolframalpha
except ImportError:
    wolframalpha = None

try:
    import requests
except ImportError:
    requests = None

try:
    import openai
except ImportError:
    openai = None

try:
    from ecapture import ecapture as ec
except ImportError:
    ec = None

# Global configuration / keys
CONFIG_FILE = "jarvis_config.json"
NOTES_FILE = "jarvis_notes.json"

DEFAULT_CONFIG = {
    "name": "Jarvis",
    "voice_enabled": False,
    "voice_rate": 185,
    "wolframalpha_api_key": "YOUR_WOLFRAMALPHA_APP_ID",
    "openweathermap_api_key": "YOUR_OPENWEATHERMAP_API_KEY",
    "openai_api_key": "YOUR_OPENAI_API_KEY"
}

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return DEFAULT_CONFIG
    return DEFAULT_CONFIG

config = load_config()

# Initialize text-to-speech engine if available and enabled
engine = None
if pyttsx3 and config.get("voice_enabled", False):
    try:
        engine = pyttsx3.init()
        # Set voice speed and select a good voice
        engine.setProperty('rate', config.get("voice_rate", 185))
        voices = engine.getProperty('voices')
        if len(voices) > 1:
            engine.setProperty('voice', voices[1].id)  # Often female/female-like voice (Friday) or male (Jarvis)
    except Exception as e:
        print(f"[*] Voice initialization warning: {e}. Falling back to text-only feedback.")
        engine = None

def speak(text):
    """Speaks out loud if TTS is available/enabled, and prints to console."""
    # Futuristically format printed response
    sys.stdout.write(f"\n[JARVIS] >>> {text}\n")
    sys.stdout.flush()
    if engine:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass

def wish_me():
    hour = datetime.datetime.now().hour
    ai_name = config.get("name", "Jarvis")
    if hour >= 0 and hour < 12:
        speak(f"Good morning, Sir. I am {ai_name}. Systems are fully operational.")
    elif hour >= 12 and hour < 18:
        speak(f"Good afternoon, Sir. Systems are online and steady.")
    else:
        speak(f"Good evening, Sir. Security perimeter is secure.")

def take_command(force_text=False):
    """
    Listens to voice if speech_recognition is available and not forced to text,
    otherwise prompts the user via stdin.
    """
    if force_text or not sr or not config.get("voice_enabled", False):
        try:
            sys.stdout.write("\n[USER] >>> ")
            sys.stdout.flush()
            user_input = sys.stdin.readline()
            if not user_input:
                return "stop"
            return user_input.strip().lower()
        except KeyboardInterrupt:
            return "stop"

    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("[*] Listening for voice input...")
        r.pause_threshold = 1.0
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=8)
            print("[*] Recognizing...")
            statement = r.recognize_google(audio, language='en-in')
            print(f"[USER] (Voice) >>> {statement}")
            return statement.lower()
        except Exception:
            # Fallback to text input if audio failed or wasn't captured
            print("[*] Voice input unavailable or silent. Switching to text mode.")
            return take_command(force_text=True)

# Jarvis-specific Iron Man protocols & features
def system_diagnostics():
    """Prints a magnificent Iron Man ARC Reactor HUD and system metrics."""
    if psutil:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        cpu_str = f"{cpu_percent}%"
        ram_str = f"{memory.percent}% used ({memory.used // (1024**2)}MB / {memory.total // (1024**2)}MB)"
        disk_str = f"{disk.percent}% used"
    else:
        cpu_str = "Nominal"
        ram_str = "Nominal"
        disk_str = "Nominal"

    battery = None
    if psutil and hasattr(psutil, "sensors_battery"):
        try:
            battery = psutil.sensors_battery()
        except Exception:
            pass

    diagnostics = f"""
============================================================
              J.A.R.V.I.S. SYSTEM DIAGNOSTICS
============================================================
       _.-^^^^^^^-._
     .'  _ _ _ _ _  '.     CPU: {cpu_str}
    /  /           \\  \\    RAM: {ram_str}
   |  |     (*)     |  |   DISK: {disk_str}
    \\  \\           /  /    OS: {platform.system()} {platform.release()}
     '.  - - - - -  .'     HOST: {platform.node()}
       '-._       _.-'      TIME: {datetime.datetime.now().strftime("%I:%M %p")}
           '-----'
============================================================
STATUS: ALL SYSTEMS NOMINAL. ARC REACTOR POWER: 100%
============================================================
"""
    if battery:
        diagnostics += f"BATTERY: {battery.percent}% {'(Charging)' if battery.power_plugged else '(Discharging)'}\n"
    speak("Initiating full system diagnostic scan. Displays are updated.")
    print(diagnostics)

def threat_assessment():
    """Performs a simulated perimeter scan and flags high resource-using processes."""
    speak("Scanning regional network and local processes for threat signature matching...")
    time.sleep(0.5)

    high_cpu_procs = []
    if psutil:
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                if proc.info['cpu_percent'] and proc.info['cpu_percent'] > 50.0:
                    high_cpu_procs.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

    print("\n--- PERIMETER DEFENSE REPORT ---")
    print("[+] Firewalls: ACTIVE")
    print("[+] External IP Check: Secured")
    print("[+] Intruders detected: ZERO")
    if high_cpu_procs:
        print("[!] Warnings: High-CPU processes detected:")
        for p in high_cpu_procs:
            print(f"    - PID {p['pid']} ({p['name']}) utilizing {p['cpu_percent']}% CPU.")
        speak("Perimeter is secure, Sir, but we have some high resource activity locally.")
    else:
        speak("Perimeter scan complete. Zero threats detected. All clean, Sir.")

def save_note(content):
    notes = []
    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE, 'r') as f:
                notes = json.load(f)
        except Exception:
            notes = []

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    note_entry = {"id": len(notes) + 1, "timestamp": timestamp, "content": content}
    notes.append(note_entry)

    with open(NOTES_FILE, 'w') as f:
        json.dump(notes, f, indent=4)
    speak(f"Entry logged successfully, Sir: '{content}'")

def list_notes():
    if not os.path.exists(NOTES_FILE):
        speak("There are no logged entries in the database, Sir.")
        return
    try:
        with open(NOTES_FILE, 'r') as f:
            notes = json.load(f)
    except Exception:
        speak("The database appears to be corrupted, Sir.")
        return

    if not notes:
        speak("There are no logged entries in the database, Sir.")
        return

    speak("Displaying your log files, Sir.")
    print("\n--- PERSONAL NOTES / DIARY ---")
    for note in notes:
        print(f"[{note['id']}] ({note['timestamp']}) {note['content']}")
    print("------------------------------")

def clear_notes():
    if os.path.exists(NOTES_FILE):
        os.remove(NOTES_FILE)
    speak("All database logs and personal entries have been wiped from memory.")

def run_protocol(protocol_name):
    if "party" in protocol_name:
        speak("House Party Protocol initiated! Deploying all active Mark suits to your location immediately.")
        print("🤖 Mark V - Active\n🤖 Mark VIII - Launching\n🤖 Mark XLII - Inbound\n🤖 Mark LXXXV - Ready")
    elif "slate" in protocol_name:
        speak("Clean Slate Protocol authorized. Detonating all active armors in 3, 2, 1... Boom. Happy New Year, Sir.")
    elif "veronica" in protocol_name:
        speak("Veronica deployment protocol active. Sending Hulkbuster module to secure the perimeter.")
        print("🛰️  Satellite deploying modular armor drop pod...")
    else:
        speak(f"Protocol '{protocol_name}' is loaded but requires Stark clearance codes.")

def open_website(url, message):
    try:
        webbrowser.open_new_tab(url)
        speak(message)
    except Exception:
        speak("I encountered an issue opening the browser, Sir.")

def search_wikipedia(query):
    if not wikipedia:
        speak("Wikipedia package is not installed, Sir. I cannot query it directly.")
        return
    speak('Searching database records...')
    try:
        results = wikipedia.summary(query, sentences=2)
        speak("According to database records:")
        speak(results)
    except wikipedia.exceptions.DisambiguationError as e:
        speak("There are multiple entries for that query, Sir. Please be more specific.")
        print(f"Options: {e.options[:5]}")
    except Exception:
        speak("My apologies, I could not retrieve any Wikipedia data for that.")

def search_google(query):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    open_website(url, f"I have pulled up the search results for {query} on your default browser, Sir.")

def ask_wolframalpha(question):
    app_id = config.get("wolframalpha_api_key", "YOUR_WOLFRAMALPHA_APP_ID")
    if app_id == "YOUR_WOLFRAMALPHA_APP_ID":
        # Safe fallback: smart local processing or simple eval
        speak("Wolfram Alpha API key is not configured, Sir. However, I can perform a standard check.")
        # Try a quick math eval if it's purely mathematical
        try:
            # Clean non-math chars
            clean_q = question.replace("what is", "").replace("calculate", "").replace(" ", "").strip()
            # Safety checks for eval
            if all(char in "0123456789+-*/()." for char in clean_q):
                res = eval(clean_q)
                speak(f"The result is {res}")
            else:
                speak("I'm afraid I cannot process complex queries without a Wolfram Alpha API key, Sir.")
        except Exception:
            speak("I could not compute that mathematically, Sir.")
        return

    if not wolframalpha:
        speak("Wolfram Alpha library is not available, Sir.")
        return

    client = wolframalpha.Client(app_id)
    try:
        res = client.query(question)
        answer = next(res.results).text
        speak(answer)
    except Exception:
        speak("I searched the computational knowledgebase, but could not retrieve a direct answer, Sir.")

def ask_openai(prompt):
    api_key = config.get("openai_api_key", "YOUR_OPENAI_API_KEY")
    if api_key == "YOUR_OPENAI_API_KEY" or not openai:
        speak("OpenAI key is not configured or module is missing. I will provide a standard assistant response instead.")
        # Simple rule-based assistant responses
        if "hello" in prompt or "hi" in prompt:
            speak("Hello, Sir! How may I assist you today in the lab?")
        elif "your purpose" in prompt:
            speak("I am designed to be an extension of your mind, assisting with lab operations and security.")
        else:
            speak("I recommend setting up the OpenAI API key in jarvis_config.json for full conversational intelligence.")
        return

    try:
        openai.api_key = api_key
        # Use new client structure or backward-compatible one
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are J.A.R.V.I.S., Tony Stark's extremely intelligent, loyal, and witty AI assistant. Keep responses relatively concise, refined, and always refer to the user as Sir."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        answer = response.choices[0].message.content.strip()
        speak(answer)
    except Exception as e:
        speak(f"I encountered an error communicating with OpenAI: {e}")

def get_weather(city_name=None):
    api_key = config.get("openweathermap_api_key", "YOUR_OPENWEATHERMAP_API_KEY")
    if api_key == "YOUR_OPENWEATHERMAP_API_KEY":
        # Fun Iron Man style fallback
        speak("OpenWeatherMap API key is missing. Providing regional satellite estimation instead.")
        temp = random.randint(18, 25)
        humidity = random.randint(45, 65)
        speak(f"Estimated regional temperature is {temp} degrees Celsius, with {humidity} percent humidity. Skies appear clear, perfect for flight tests.")
        return

    if not requests:
        speak("Requests library is not available to retrieve weather data.")
        return

    if not city_name:
        speak("Which city should I check the weather for, Sir?")
        city_name = take_command()
        if city_name == "none":
            return

    base_url = "https://api.openweathermap.org/data/2.5/weather?"
    complete_url = base_url + "appid=" + api_key + "&q=" + city_name + "&units=metric"
    try:
        response = requests.get(complete_url)
        x = response.json()
        if x.get("cod") != "404":
            y = x["main"]
            temp = y["temp"]
            humidity = y["humidity"]
            z = x["weather"]
            desc = z[0]["description"]
            speak(f"In {city_name}, the temperature is {temp} degrees Celsius. Humidity is {humidity} percent, with {desc}.")
        else:
            speak(f"I could not locate city records for '{city_name}', Sir.")
    except Exception:
        speak("Weather services are currently unreachable, Sir.")

def capture_photo():
    if not ec:
        speak("The camera capture driver 'ecapture' is not installed or configured, Sir.")
        return
    try:
        speak("Activating camera systems. 3, 2, 1, capturing.")
        ec.capture(0, "Jarvis Camera", "img.jpg")
        speak("Image captured successfully and saved to your directory.")
    except Exception as e:
        speak(f"I was unable to gain camera control, Sir. Reason: {e}")

# Process and route queries
def process_statement(statement):
    if not statement or statement == "none":
        return True

    # Standard exit commands
    if any(bye_cmd in statement for bye_cmd in ["good bye", "ok bye", "stop", "exit", "shutdown", "power down"]):
        speak("Deactivating system subsystems. Goodbye, Sir.")
        return False

    # Wikipedia command
    elif 'wikipedia' in statement:
        query = statement.replace("wikipedia", "").strip()
        search_wikipedia(query)

    # Open basic sites
    elif 'open youtube' in statement:
        open_website("https://www.youtube.com", "YouTube is now loaded on your displays, Sir.")

    elif 'open google' in statement:
        open_website("https://www.google.com", "Google is open, Sir.")

    elif 'open gmail' in statement:
        open_website("https://mail.google.com", "Accessing Gmail portals.")

    # Time inquiry
    elif 'time' in statement:
        strTime = datetime.datetime.now().strftime("%I:%M:%S %p")
        speak(f"The current local time is {strTime}, Sir.")

    # News search
    elif 'news' in statement:
        open_website("https://timesofindia.indiatimes.com/home/headlines", "Retrieving Times of India feed.")

    # Camera actions
    elif any(cam_cmd in statement for cam_cmd in ["camera", "take a photo", "capture"]):
        capture_photo()

    # Diagnostics / Status check
    elif any(diag_cmd in statement for diag_cmd in ["diagnostic", "status report", "system status", "system diagnostic"]):
        system_diagnostics()

    # Threat assessment
    elif any(threat_cmd in statement for threat_cmd in ["threat", "threat assessment", "scan perimeter", "perimeter scan"]):
        threat_assessment()

    # Notes / Logs management
    elif "save note" in statement or "log note" in statement or "write note" in statement:
        # Extract the actual note content
        content = statement.replace("save note", "").replace("log note", "").replace("write note", "").strip()
        if not content:
            speak("What content would you like me to log, Sir?")
            content = take_command()
        if content and content != "none":
            save_note(content)

    elif any(note_cmd in statement for note_cmd in ["list notes", "show notes", "read logs", "show logs"]):
        list_notes()

    elif any(clear_cmd in statement for clear_cmd in ["clear notes", "delete logs", "wipe notes"]):
        clear_notes()

    # Protocol initiations
    elif "protocol" in statement:
        # e.g., initiate house party protocol
        run_protocol(statement)

    # Custom Google Search
    elif 'search for' in statement and 'on google' in statement:
        query = statement.replace('search for', '').replace('on google', '').strip()
        if query:
            search_google(query)
        else:
            speak("What should I search for on Google, Sir?")

    elif 'search' in statement:
        query = statement.replace("search", "").strip()
        search_google(query)

    # Wolfram Alpha computations
    elif 'ask' in statement or 'calculate' in statement:
        question = statement.replace("ask", "").replace("calculate", "").strip()
        if not question:
            speak("What should I calculate or ask, Sir?")
            question = take_command()
        if question and question != "none":
            ask_wolframalpha(question)

    # Identity queries
    elif any(who_cmd in statement for who_cmd in ["who are you", "what can you do", "introduce yourself"]):
        speak("I am J.A.R.V.I.S., your personal AI companion and system interface. I oversee home, laboratory, and suit mechanics.")

    # Weather queries
    elif "weather" in statement:
        # Try to parse city name
        words = statement.split()
        city = None
        if "in" in words:
            try:
                city = words[words.index("in") + 1]
            except IndexError:
                pass
        get_weather(city)

    # Fallback / Conversational AI via OpenAI or Rule-based
    else:
        # Treat any unhandled statement as a direct conversational query
        ask_openai(statement)

    return True

def run_web_server():
    """Launches the Flask web application backend and desktop UI."""
    speak("Initializing Web Desktop core databases...")
    import jarvis_app
    # Auto-open browser window on startup
    try:
        webbrowser.open_new_tab("http://127.0.0.1:5000")
    except Exception:
        pass
    jarvis_app.app.run(host="127.0.0.1", port=5000, debug=False)

def main():
    # Handle optional command-line flags
    if "--web" in sys.argv:
        run_web_server()
        return
    if "--diagnostics" in sys.argv:
        system_diagnostics()
        return
    if "--threat" in sys.argv:
        threat_assessment()
        return

    # Check config voice mode or environment variables
    # Auto-disable voice in non-tty/headless test environments
    if not sys.stdin.isatty():
        config["voice_enabled"] = False

    wish_me()
    running = True
    while running:
        speak("How may I assist you today, Sir?")
        statement = take_command()
        running = process_statement(statement)

if __name__ == '__main__':
    main()
