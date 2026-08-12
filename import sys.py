import sys
import datetime
import os
import time
import subprocess
import json

# Globally cached objects for optimized performance
_engine = None
_recognizer = None
_microphone = None
_session = None

# Support dual-mode operation: speech-based voice mode and terminal-based text mode
TEXT_MODE = "--text" in sys.argv or "--text-mode" in sys.argv

def init_engine():
    """
    Lazily initialize the pyttsx3 engine.
    Caches the engine globally to optimize startup latency and reuse resources.
    """
    global _engine
    if _engine is not None:
        return _engine
    try:
        import pyttsx3
        # Attempt platform-specific SAPI5 engine initialization first, fallback to default
        try:
            _engine = pyttsx3.init('sapi5')
        except Exception:
            _engine = pyttsx3.init()
        voices = _engine.getProperty('voices')
        if len(voices) > 1:
            _engine.setProperty('voice', voices[1].id)
        elif len(voices) > 0:
            _engine.setProperty('voice', voices[0].id)
        _engine.setProperty('rate', 175)
    except Exception:
        # Fallback gracefully to None if voice initialization fails (e.g. headless)
        _engine = None
    return _engine

def speak(text):
    """
    Outputs the text to speech or console print depending on the mode.
    """
    print(text)
    if TEXT_MODE:
        return
    engine = init_engine()
    if engine is not None:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass

def wishMe():
    hour = datetime.datetime.now().hour
    if hour >= 0 and hour < 12:
        speak("Good morning!")
    elif hour >= 12 and hour < 18:
        speak("Good afternoon!")
    else:
        speak("Good evening!")

def get_session():
    """
    Lazily initialize and return a requests.Session to enable HTTP connection pooling.
    Reduces SSL handshake and connection establishment overhead.
    """
    global _session
    if _session is None:
        import requests
        _session = requests.Session()
    return _session

def get_speech_recognition():
    """
    Lazily import and cache speech_recognition objects (Recognizer and Microphone).
    Avoids querying system audio devices repeatedly.
    """
    global _recognizer, _microphone
    import speech_recognition as sr
    if _recognizer is None:
        _recognizer = sr.Recognizer()
    if _microphone is None:
        _microphone = sr.Microphone()
    return sr, _recognizer, _microphone

def takeCommand():
    """
    Captures input from the user. Automatically falls back to text mode
    if the voice engine or microphone fails to initialize.
    """
    global TEXT_MODE
    if TEXT_MODE:
        try:
            statement = input("Enter command: ")
            return statement.lower()
        except (EOFError, KeyboardInterrupt):
            return "stop"

    try:
        sr, r, mic = get_speech_recognition()
        with mic as source:
            print("Listening...")
            audio = r.listen(source)
            statement = r.recognize_google(audio, language='en-in')
            print(f"You said: {statement}\n")
            return statement.lower()
    except Exception:
        # Automatic fallback to text mode on system error (e.g., no mic, missing pyaudio)
        TEXT_MODE = True
        return takeCommand()

def execute_command(statement):
    """
    Executes a single conversational command.
    Returns True to continue the loop, False to exit.
    """
    if statement == "none":
        return True

    if "good bye" in statement or "ok bye" in statement or "stop" in statement:
        speak("Friday is shutting down. Goodbye!")
        return False

    if 'wikipedia' in statement:
        speak('Searching Wikipedia...')
        statement = statement.replace("wikipedia", "")
        try:
            import wikipedia
            results = wikipedia.summary(statement, sentences=2)
            speak("According to Wikipedia")
            speak(results)
        except Exception:
            speak("Sorry, I couldn't find anything on Wikipedia.")

    elif 'open youtube' in statement:
        import webbrowser
        webbrowser.open_new_tab("https://www.youtube.com")
        speak("YouTube is open now")

    elif 'open google' in statement:
        import webbrowser
        webbrowser.open_new_tab("https://www.google.com")
        speak("Google is open now")

    elif 'open gmail' in statement:
        import webbrowser
        webbrowser.open_new_tab("https://mail.google.com")
        speak("Gmail is open now")

    elif 'time' in statement:
        strTime = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"The time is {strTime}")

    elif 'news' in statement:
        import webbrowser
        webbrowser.open_new_tab("https://timesofindia.indiatimes.com/home/headlines")
        speak('Here are some headlines from the Times of India')

    elif "camera" in statement or "take a photo" in statement:
        try:
            from ecapture import ecapture as ec
            ec.capture(0, "camera", "img.jpg")
        except Exception:
            speak("Sorry, I could not access the camera.")

    elif 'search for' in statement and 'on google' in statement:
        query = statement.replace('search for', '').replace('on google', '').strip()
        if query:
            import webbrowser
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open_new_tab(url)
            speak(f"Here are the Google search results for {query}")
        else:
            speak("What should I search for?")

    elif 'search' in statement:
        query = statement.replace("search", "").strip()
        import webbrowser
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open_new_tab(url)
        speak(f"Here are the Google search results for {query}")

    elif 'ask' in statement:
        speak('What question do you want to ask?')
        question = takeCommand()
        app_id = "YOUR_WOLFRAMALPHA_APP_ID"
        try:
            import wolframalpha
            client = wolframalpha.Client(app_id)
            res = client.query(question)
            answer = next(res.results).text
            speak(answer)
        except Exception:
            speak("Sorry, I could not compute that.")

    elif 'who are you' in statement or 'what can you do' in statement:
        speak('I am Friday, your personal assistant. I can open websites, search the internet, check the weather, answer questions, and much more.')

    elif "weather" in statement:
        api_key = "YOUR_OPENWEATHERMAP_API_KEY"
        base_url = "https://api.openweathermap.org/data/2.5/weather?"
        speak("Which city should I check the weather for?")
        city_name = takeCommand()
        complete_url = base_url + "appid=" + api_key + "&q=" + city_name + "&units=metric"
        try:
            session = get_session()
            response = session.get(complete_url)
            x = response.json()
            if x["cod"] != "404":
                y = x["main"]
                current_temperature = y["temp"]
                current_humidity = y["humidity"]
                z = x["weather"]
                weather_description = z[0]["description"]
                speak(f"Temperature in Celsius is {current_temperature}. Humidity is {current_humidity} percent. Weather description: {weather_description}")
            else:
                speak("City not found. Please try again.")
        except Exception:
            speak("Sorry, I could not retrieve the weather info.")

    else:
        speak("I'm sorry, I didn't quite catch that. Could you please repeat or rephrase your command?")

    return True

if __name__ == '__main__':
    wishMe()
    while True:
        speak("How may I help you?")
        statement = takeCommand()
        if not execute_command(statement):
            break
