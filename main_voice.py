#!/usr/bin/env python3

"""
==============================================================================================
Author:         yxshag
Created:        23-07-2026
GitHub:         https://github.com/yxshag

Project:        SAGE-Search , Assist, Guide, Execute
File:           main_voice.py
Description:    Always-listening voice entry point for SAGE. Captures mic input, transcribes
                it, and only acts on commands starting with the wake word "sage" (plus 
                common mishearings like "say"). Runs the same 5-tool tool-calling loop as 
                the text version against the local Ollama model, speaking responses aloud 
                via pyttsx3. Risky actions (add/delete reminder) still require a typed y/n 
                confirm rather than a spoken one, to avoid misheard "yes/no" triggering 
                destructive actions. Also handles suppressing noisy ALSA/JACK terminal 
                warnings and exits on "quit"/"exit"/"stop listening."
==============================================================================================
"""

import json
import os
import contextlib
import ollama
import speech_recognition as sr

from utils import TOOLS, TOOL_FUNCTIONS, RISKY_TOOLS, MODEL, confirm, WAKE_WORD_VARIANTS
import db
from voice import calibrate_for_ambient_noise, listen_for_speech, speak, tts_engine
from main import execute_tool_call


#Defining new context manager
@contextlib.contextmanager
def quiet_stderr():
    devnull_fd = os.open(os.devnull, os.O_RDWR)
    #File descriptor 2 represents the stderr warning
    old_stderr_fd = os.dup(2)
    #Silencing all the Cl level warnings 
    os.dup2(devnull_fd, 2)
    try:
        #Give back control to the main function
        yield
    finally:
        #When the function is over, replace the file decriptor to the original one
        #If this step is not done then the warnings will be silenced forever not just in our program
        os.dup2(old_stderr_fd, 2)
        os.close(old_stderr_fd)
        os.close(devnull_fd)

def strip_wake_word(text: str) -> str | None:
    """
    Strips a leading wake word variant and surrounding punctuation from the text.
    Returns the remaining prompt string, or None if no wake word was matched.
    """
    normalized = text.strip().lower()

    matched_variant = None
    for variant in WAKE_WORD_VARIANTS:
        if normalized.startswith(variant):
            matched_variant = variant
            break
    if matched_variant is None:
        return None
    remainder = text.strip()[len(matched_variant):].lstrip(",").strip()
    return remainder


def voice_loop():
    """
    Runs the main voice interaction loop for the SAGE assistant.

    Initializes system resources, calibrates the microphone, and continuously listens 
    for user input via speech recognition. Input is filtered for wake words and exit 
    triggers; valid prompts are appended to the conversation history and passed to 
    the Ollama model. If the model generates tool calls, those functions are executed, 
    and the results are fed back for a follow-up response before speaking to the user.

    Side Effects:
        - Initializes the local database (`db.init_db()`).
        - Modifies microphone levels during ambient noise calibration.
        - Outputs text directly to stdout and streams audio output via `speak()`.
    """
    print(f"SAGE (voice) is starting (using {MODEL}).\n")
    db.init_db()

    with quiet_stderr():
        mic = sr.Microphone()
        calibrate_for_ambient_noise(mic)

    messages = []

    while True:
        with quiet_stderr():
            heard = listen_for_speech(mic)
        if heard is None:
            continue  
        print(f"You said: {heard}")
        command = strip_wake_word(heard)
        if command is None:
            continue 
        #If the user just said "SAGE" and nothing else.
        if not command:
            speak("Yes?")
            print("SAGE: Yes?")
            continue
        heard = command
        exit_phrases = ("quit", "exit", "stop listening")
        #exit loop
        if any(phrase in heard.strip().lower() for phrase in exit_phrases):
            speak("Goodbye!")
            print("SAGE: Goodbye!")
            break
        messages.append({"role": "user", "content": heard})
        response = ollama.chat(model=MODEL, messages=messages, tools=TOOLS)
        message = response["message"]
        messages.append(message)
        tool_calls = message.get("tool_calls")
        #Run tool calls if necessary
        if tool_calls:
            for call in tool_calls:
                result = execute_tool_call(call)
                messages.append({"role": "tool", "content": result})
            follow_up = ollama.chat(model=MODEL, messages=messages)
            final_message = follow_up["message"]
            messages.append(final_message)
            print(f"SAGE: {final_message['content']}")
            speak(final_message["content"])
        else:
            print(f"SAGE: {message['content']}")
            speak(message["content"])


if __name__ == "__main__":
    voice_loop()
