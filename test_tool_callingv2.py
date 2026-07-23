#!/usr/bin/env python3

"""
==============================================================================================
Author:         yxshag
Created:        16-07-2026
GitHub:         https://github.com/yxshag

Project:        SAGE-Search , Assist, Guide, Execute
File:           test_tool_callingv2.py
Description:    Confirming whether the model can reliably call the correct tools.This script
                is written as the original version of this file had only 1 tool calling so 
                just to clarify whether the model was not performing well due to the bias 
                of only 1 tool being present. This script provides the model 2 tools and 
                4 prompts to check accuracy.
==============================================================================================
"""

import ollama
import random
from datetime import datetime
from utils import *

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local time.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "flip_a_coin",
            "description": "Flip a coin and return heads or tails.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
    "flip_a_coin": flip_a_coin,
}


def run_prompt(prompt: str):
    """
    Executes the prompt and returns the answer of the LLM/SLM and also keeps a track of whether the model borrowed used any tool call or not.
    """
    print(f"\n--- Prompt: '{prompt}' ---")

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        tools=TOOLS,
    )

    message = response["message"]

    tool_calls = message.get("tool_calls")

    if tool_calls:
        print(f"[Model requested {len(tool_calls)} tool call(s)]")
        for call in tool_calls:
            name = call["function"]["name"]
            args = call["function"]["arguments"]
            print(f"  -> wants to call: {name}({args})")

            func = TOOL_FUNCTIONS.get(name)
            if func:
                result = func()
                print(f"  -> tool result: {result}")
            else:
                print(f"  -> WARNING: model called unknown tool '{name}'")
    else:
        print("[No tool call — plain text response]")
        print(f"  -> {message['content']}")


def main():
    test_prompts = [
        "What time is it right now?",
        "Flip a coin for me.",
        "Tell me a fun fact about octopuses.",
        "I'm running late, can you help me out?",
    ]

    for prompt in test_prompts:
        run_prompt(prompt)


if __name__ == "__main__":
    main()
