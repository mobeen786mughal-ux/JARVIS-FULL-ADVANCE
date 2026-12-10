# voice.py
import pyttsx3
import speech_recognition as sr

engine = pyttsx3.init()
def speak(text):
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening... Sir")
        audio = r.listen(source)
        try:
            return r.recognize_google(audio, language='ur-PK').lower()
        except:
            return ""
