#!/usr/bin/env python3

"""
==============================================================================================
Author:         yxshag
Created:        14-07-2026
GitHub:         https://github.com/yxshag

Project:        SAGE-Search , Assist, Guide, Execute
File:           test_connection.py
Description:    Sanity check: this script checks if ollama is properly installed on your
                system so that python is able to interact with it to get answers from the 
                MODEL.
==============================================================================================
"""

import ollama
import time
from utils import MODEL

"""
Default model is set to qwen2.5:0.5b, this is the one that runs smoothly for me
Depending on the specs of your System, go to an AI chatbot and ask if which model you should install with your specs of the pc
Then download the model with the help of ollama in your CLI. This prompt should'nt be taking anymore than 1 sec,
because then the voice assisstant will be very difficult to do conversations with.
"""

def main():
    start=time.time()
    print(f"Sending a test message to {MODEL}...\n")
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "user", "content": "In one sentence, introduce yourself as SAGE, a personal assistant."}
        ],
    )

    print("Response from model:")
    print(response["message"]["content"])
    end=time.time()
    print("Time taken:", end-start)


if __name__ == "__main__":
    main()
