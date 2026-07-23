#!/usr/bin/env python3

"""
==============================================================================================
Author:         yxshag
Created:        14-07-2026
GitHub:         https://github.com/yxshag

Project:        SAGE-Search , Assist, Guide, Execute
File:           test_tool_calling.py
Description:    Sanity check: Isolated Tool-Calling 
                We give the model 3 different prompts and check if the model is able to 
                recognise which prompts require the tools. If the model is not doing too well
                then we need to upgrade the model. Out of the 3 prompts, one is easy, one is 
                medium, and one is pretty hard to recognise.
==============================================================================================
"""

import ollama
from utils import MODEL, get_current_time


#List of all the different tools/functionalities that we want to provdie SAGE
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
    }
]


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

            if name == "get_current_time":
                result = get_current_time()
                print(f"  -> tool result: {result}")
    else:
        print("[No tool call — plain text response]")
        print(f"  -> {message['content']}")


def main():
    test_prompts = [
        "What time is it right now?",
        "Tell me a fun fact about octopuses.",
        "I'm running late, can you help me out?",
    ]

    for prompt in test_prompts:
        run_prompt(prompt)


if __name__ == "__main__":
    main()
