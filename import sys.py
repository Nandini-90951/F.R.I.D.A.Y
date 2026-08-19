import datetime
import webbrowser

# Bolt optimization: Removed unused top-level imports (sys, os, time, subprocess, json, openai)
# and converted heavy third-party imports (speech_recognition, pyttsx3, wikipedia, ecapture, wolframalpha, requests)
# to lazy imports inside their respective functions/branches. This reduces module load time and startup latency.

_engine = None

def _get_engine():
    global _engine
    if _engine is None:
        import pyttsx3
        try:
            _engine = pyttsx3.init('sapi5')
        except Exception:
            _engine = pyttsx3.init()
        voices = _engine.getProperty('voices')
        if len(voices) > 1:
            _engine.setProperty('voice', voices[1].id)
        _engine.setProperty('rate', 175)
    return _engine

def speak(text):
    eng = _get_engine()
    eng.say(text)
    eng.runAndWait()

def wishMe():
    hour = datetime.datetime.now().hour
    if hour >= 0 and hour < 12:
        speak("Good morning!")
    elif hour >= 12 and hour < 18:
        speak("Good afternoon!")
    else:
        speak("Good evening!")

def takeCommand():
    import speech_recognition as sr
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = r.listen(source)
        try:
            statement = r.recognize_google(audio, language='en-in')
            print(f"You said: {statement}\n")
        except Exception as e:
            speak("Sorry, could you please repeat that?")
            return "None"
        return statement.lower()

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
                import wikipedia
                results = wikipedia.summary(statement, sentences=2)
                speak("According to Wikipedia")
                speak(results)
            except Exception as e:
                speak("Sorry, I couldn't find anything on Wikipedia.")

        elif 'open youtube' in statement:
            webbrowser.open_new_tab("https://www.youtube.com")
            speak("YouTube is open now")

        elif 'open google' in statement:
            webbrowser.open_new_tab("https://www.google.com")
            speak("Google is open now")

        elif 'open gmail' in statement:
            webbrowser.open_new_tab("https://mail.google.com")
            speak("Gmail is open now")

        elif 'time' in statement:
            strTime = datetime.datetime.now().strftime("%H:%M:%S")
            speak(f"The time is {strTime}")

        elif 'news' in statement:
            webbrowser.open_new_tab("https://timesofindia.indiatimes.com/home/headlines")
            speak('Here are some headlines from the Times of India')

        elif "camera" in statement or "take a photo" in statement:
            from ecapture import ecapture as ec
            ec.capture(0, "camera", "img.jpg")

        elif 'search for' in statement and 'on google' in statement:
            query = statement.replace('search for', '').replace('on google', '').strip()
            if query:
                url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                webbrowser.open_new_tab(url)
                speak(f"Here are the Google search results for {query}")
            else:
                speak("What should I search for?")

        elif 'search' in statement:
            query = statement.replace("search", "").strip()
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open_new_tab(url)
            speak(f"Here are the Google search results for {query}")

        elif 'ask' in statement:
            speak('What question do you want to ask?')
            question = takeCommand()
            app_id = "YOUR_WOLFRAMALPHA_APP_ID"
            import wolframalpha
            client = wolframalpha.Client(app_id)
            try:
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
            import requests
            response = requests.get(complete_url)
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

        else:
            speak("I'm sorry, I didn't quite catch that. Could you please repeat or rephrase your command?")
