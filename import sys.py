import sys
import datetime
import os
import time
import subprocess

# ---------------------------------------------------------
# Dual-Mode Operation & State Optimization
# ---------------------------------------------------------
# Support `--text` or `--text-mode` flags or automatic text fallback
# when voice/speech components are unavailable or fail to load.
TEXT_MODE = "--text" in sys.argv or "--text-mode" in sys.argv

# ---------------------------------------------------------
# Caching & Lazy Loading Helper Functions
# ---------------------------------------------------------

# Lazily initialized text-to-speech engine
_engine = None

def init_engine():
    """
    Lazily initialize the pyttsx3 text-to-speech engine on-demand.
    Prevents startup latency and cross-platform init crashes on Linux/macOS.
    """
    global _engine, TEXT_MODE
    if _engine is None and not TEXT_MODE:
        try:
            import pyttsx3
            # Try Windows-specific sapi5 first, fall back to default
            try:
                _engine = pyttsx3.init('sapi5')
            except Exception:
                _engine = pyttsx3.init()

            # Configure voices safely
            try:
                voices = _engine.getProperty('voices')
                if len(voices) > 1:
                    _engine.setProperty('voice', voices[1].id)
                elif len(voices) > 0:
                    _engine.setProperty('voice', voices[0].id)
            except Exception:
                pass

            # Configure speaking rate
            try:
                _engine.setProperty('rate', 175)
            except Exception:
                pass
        except ImportError:
            # Fall back to text mode if pyttsx3 is not installed
            TEXT_MODE = True
            _engine = None
    return _engine


def speak(text):
    """
    Speak output using the lazy text-to-speech engine.
    Always prints to terminal to ensure visibility and ease of testing.
    """
    # Print the speech output to the console for user visibility and testing
    print(f"Friday: {text}")
    if not TEXT_MODE:
        engine = init_engine()
        if engine is not None:
            try:
                engine.say(text)
                engine.runAndWait()
            except Exception:
                pass


# Globally cached speech recognition components to prevent redundant audio querying
_recognizer = None
_microphone = None

def get_speech_recognition_components():
    """
    Lazily load and cache speech recognition components.
    Ensures speech_recognition modules are only imported when required and
    reused across conversation turns to eliminate setup overhead.
    """
    global _recognizer, _microphone, TEXT_MODE
    if _recognizer is None:
        try:
            import speech_recognition as sr
            _recognizer = sr.Recognizer()
            try:
                _microphone = sr.Microphone()
            except Exception as e:
                _microphone = None
                print(f"Warning: Microphone initialization failed: {e}")
        except ImportError:
            TEXT_MODE = True
            _recognizer = None
            _microphone = None
    return _recognizer, _microphone


def takeCommand():
    """
    Capture user commands either from microphone (speech mode) or terminal (text mode fallback).
    """
    if TEXT_MODE:
        try:
            statement = input("You: ")
            return statement.lower()
        except (KeyboardInterrupt, EOFError):
            return "stop"

    r, mic = get_speech_recognition_components()
    if mic is None or r is None:
        # Fall back to text mode automatically
        print("Speech recognition or microphone not available. Falling back to text mode.")
        try:
            statement = input("You: ")
            return statement.lower()
        except (KeyboardInterrupt, EOFError):
            return "stop"

    try:
        with mic as source:
            print("Listening...")
            audio = r.listen(source)
            import speech_recognition as sr
            statement = r.recognize_google(audio, language='en-in')
            print(f"You said: {statement}\n")
    except Exception as e:
        speak("Sorry, could you please repeat that?")
        return "none"
    return statement.lower()


# Lazily loaded and globally cached HTTP requests Session for HTTP connection pooling
_session = None

def get_http_session():
    """
    Lazily initialize and cache a requests.Session object.
    Enables HTTP connection pooling, reducing TCP connection and SSL handshake
    overhead for repeated API requests (such as the weather API).
    """
    global _session
    if _session is None:
        import requests
        _session = requests.Session()
    return _session


def open_browser(url):
    """
    Lazily import webbrowser and open the specified URL in a new tab.
    Eliminates import overhead at startup.
    """
    import webbrowser
    webbrowser.open_new_tab(url)


def wishMe():
    """
    Greet the user based on the current time of day.
    """
    hour = datetime.datetime.now().hour
    if hour >= 0 and hour < 12:
        speak("Good morning!")
    elif hour >= 12 and hour < 18:
        speak("Good afternoon!")
    else:
        speak("Good evening!")


def execute_command(statement):
    """
    Execute the matching action for the given statement.
    Returns True if the assistant should continue running, False if it should shut down.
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
        except Exception as e:
            speak("Sorry, I couldn't find anything on Wikipedia.")

    elif 'open youtube' in statement:
        open_browser("https://www.youtube.com")
        speak("YouTube is open now")

    elif 'open google' in statement:
        open_browser("https://www.google.com")
        speak("Google is open now")

    elif 'open gmail' in statement:
        open_browser("https://mail.google.com")
        speak("Gmail is open now")

    elif 'time' in statement:
        strTime = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"The time is {strTime}")

    elif 'news' in statement:
        open_browser("https://timesofindia.indiatimes.com/home/headlines")
        speak('Here are some headlines from the Times of India')

    elif "camera" in statement or "take a photo" in statement:
        try:
            from ecapture import ecapture as ec
            ec.capture(0, "camera", "img.jpg")
        except Exception as e:
            speak("Sorry, camera module is not available or failed.")

    elif 'search for' in statement and 'on google' in statement:
        query = statement.replace('search for', '').replace('on google', '').strip()
        if query:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            open_browser(url)
            speak(f"Here are the Google search results for {query}")
        else:
            speak("What should I search for?")

    elif 'search' in statement:
        query = statement.replace("search", "").strip()
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        open_browser(url)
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
        except Exception as e:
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
            session = get_http_session()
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
        except Exception as e:
            speak("Sorry, weather API is not reachable or configured correctly.")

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
