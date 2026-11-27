import speech_recognition as sr
import requests
import pyttsx3

API_URL = "http://localhost:5050/control"

recognizer = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty("rate", 170)

def speak(text):
    print("🗣️", text)
    engine.say(text)
    engine.runAndWait()

def listen():
    with sr.Microphone() as source:
        print("🎧 Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source, timeout=25)

    try:
        command = recognizer.recognize_google(audio).lower()
        print("🎙️ Heard:", command)
        return command
    except:
        speak("Sorry, I didn't catch that")
        return ""

while True:
    command = listen()

    if "start" in command:
        requests.get(f"{API_URL}?action=start")
        speak("Starting object detection")

    elif "stop" in command:
        requests.get(f"{API_URL}?action=stop")
        speak("Stopping object detection")

    elif "silent" in command:
        requests.get(f"{API_URL}?action=silent")
        speak("Silent mode activated")

    elif "navigation mode" in command:
        requests.get(f"{API_URL}?action=navigation")
        speak("Navigation mode activated")

    elif "what is in front" in command:
        requests.get(f"{API_URL}?action=query")
        speak("Checking what is in front")

    elif "exit" in command:
        speak("Exiting system")
        break