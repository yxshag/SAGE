#!/usr/bin/env python3

"""
==============================================================================================
Author:         yxshag
Created:        17-07-2026
GitHub:         https://github.com/yxshag

Project:        SAGE-Search , Assist, Guide, Execute
File:           voice.py
Description:    Utility Storage: this file is present to keep all the utils available at hand 
                for the project to import and use in any file within the scope of this project.
==============================================================================================
"""



import speech_recognition as sr
import pyttsx3

recognizer = sr.Recognizer()
recognizer.pause_threshold=2.0
recognizer.non_speaking_duration=1.0
tts_engine = pyttsx3.init()


def calibrate_for_ambient_noise(mic, duration=3):
    """Run once at startup so the recognizer adapts to your room's noise level."""
    print("Calibrating for background noise... (stay quiet for a moment)")
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=duration)
    print("Calibration done. SAGE is now listening.\n")


def listen_for_speech(mic) -> str | None:
    """
    Captures audio from a microphone for up to 500 seconds and converts it to text using
    Google's speech recognition API, returning None if speech is unintelligible or
    encounters an error.
    """
    with mic as source:
        try:
            audio = recognizer.listen(source, timeout=None, phrase_time_limit=500)
        except sr.WaitTimeoutError:
            return None

    try:
        text = recognizer.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"[Speech recognition service error: {e}]")
        return None


def speak(text: str):
    """Speak text aloud using offline TTS."""
    tts_engine.say(text)
    tts_engine.runAndWait()


if __name__ == "__main__":
    #Quick short test
    mic = sr.Microphone()
    calibrate_for_ambient_noise(mic)

    print("Say something...")
    heard = listen_for_speech(mic)

    if heard:
        print(f"You said: {heard}")
        speak(f"You said: {heard}")
    else:
        print("Didn't catch anything understandable.")
