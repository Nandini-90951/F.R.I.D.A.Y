import sys
import datetime

# Global speech engine and text fallback configuration
engine = None
text_mode = False
engine_initialized = False

# OPTIMIZATION: Cache speech recognition objects and HTTP session globally to avoid repeated overhead
_recognizer_cache = None
_microphone_cache = None
_requests_session_cache = None

def init_engine():
    """Lazy-initialize the speech engine and fallback configuration to optimize startup."""
    global engine, text_mode, engine_initialized
    if engine_initialized:
        return
    engine_initialized = True
    # If text mode is already enabled via test configuration or CLI arguments
    if text_mode or "--text" in sys.argv or "--text-mode" in sys.argv:
        text_mode = True
        return
    try:
        # OPTIMIZATION: Only import pyttsx3 inside voice-mode path to save startup time.
        import pyttsx3
        # Robust cross-platform speech engine driver initialization.
        if sys.platform == 'win32':
            engine = pyttsx3.init('sapi5')
        else:
            engine = pyttsx3.init()  # Default driver for Linux and macOS.

        voices = engine.getProperty('voices')
        if voices and len(voices) > 1:
            engine.setProperty('voice', voices[1].id)
        engine.setProperty('rate', 175)
    except Exception as e:
        # Elegant automatic fallback to text mode if audio/speech initialization fails.
        print(f"Voice engine initialization failed ({e}). Falling back to Text Mode.")
        text_mode = True

def speak(text):
    global text_mode, engine
    if not engine_initialized:
        init_engine()
    # Print output to standard terminal so it's always readable.
    print(f"Friday: {text}")
    if not text_mode and engine is not None:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass

def open_browser(url):
    """Lazy-load webbrowser module and open the specified URL to optimize startup."""
    import webbrowser
    webbrowser.open_new_tab(url)

def wishMe():
    hour = datetime.datetime.now().hour
    if hour >= 0 and hour < 12:
        speak("Good morning!")
    elif hour >= 12 and hour < 18:
        speak("Good afternoon!")
    else:
        speak("Good evening!")

def takeCommand():
    global text_mode, _recognizer_cache, _microphone_cache
    if not engine_initialized:
        init_engine()
    if text_mode:
        try:
            # Elegant text input fallback
            statement = input("You: ")
            return statement.lower().strip()
        except (KeyboardInterrupt, EOFError):
            return "stop"

    try:
        # OPTIMIZATION: Lazy import speech_recognition to speed up startup.
        import speech_recognition as sr

        # OPTIMIZATION: Reuse Recognizer and Microphone instances to avoid expensive device re-querying via PortAudio.
        if _recognizer_cache is None:
            _recognizer_cache = sr.Recognizer()
        if _microphone_cache is None:
            _microphone_cache = sr.Microphone()

        r = _recognizer_cache
        with _microphone_cache as source:
            print("Listening...")
            audio = r.listen(source)
            try:
                statement = r.recognize_google(audio, language='en-in')
                print(f"You said: {statement}\n")
                return statement.lower()
            except Exception:
                speak("Sorry, could you please repeat that?")
                return "None"
    except Exception as e:
        # Elegant fallback to terminal input if audio/microphone device is missing.
        print(f"Microphone or speech recognition not available ({e}). Switching to Text Mode.")
        text_mode = True
        return takeCommand()

if __name__ == '__main__':
    wishMe()
    while True:
        speak("How may I help you?")
        statement = takeCommand()
        if statement == "none":
            continue

        if "good bye" in statement or "ok bye" in statement or "stop" in statement:
            speak("Friday is shutting down. Goodbye!")
            break

        if 'wikipedia' in statement:
            speak('Searching Wikipedia...')
            statement = statement.replace("wikipedia", "")
            try:
                # OPTIMIZATION: Lazy-load heavy optional module wikipedia.
                import wikipedia
                results = wikipedia.summary(statement, sentences=2)
                speak("According to Wikipedia")
                speak(results)
            except Exception:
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
                # OPTIMIZATION: Lazy-load heavy optional module ecapture.
                from ecapture import ecapture as ec
                ec.capture(0, "camera", "img.jpg")
            except Exception:
                speak("Sorry, I could not access the camera.")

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
            try:
                # OPTIMIZATION: Lazy-load heavy optional module wolframalpha.
                import wolframalpha
                app_id = "YOUR_WOLFRAMALPHA_APP_ID"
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
            try:
                # OPTIMIZATION: Lazy-load requests only on-demand.
                import requests

                # OPTIMIZATION: Reuse requests.Session globally to enable HTTP connection pooling, reducing TCP and SSL handshakes.
                if _requests_session_cache is None:
                    _requests_session_cache = requests.Session()

                complete_url = base_url + "appid=" + api_key + "&q=" + city_name + "&units=metric"
                response = _requests_session_cache.get(complete_url)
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
                speak("Sorry, I could not retrieve the weather information.")

        else:
            speak("I'm sorry, I didn't quite catch that. Could you please repeat or rephrase your command?")
