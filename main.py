#!/usr/bin/env python3

"""
==============================================================================================
Author:         yxshag
Created:        16-07-2026
GitHub:         https://github.com/yxshag

Project:        SAGE-Search , Assist, Guide, Execute
File:           main.py
Description:    A text-based AI assistant engineered to manage tool execution safely.
                Sanity checks the security layer for risky system calls, handles read-only queries,
                and drives natural conversations—serving as the core text-based prototype
                ahead of the voice interface rollout.
==============================================================================================
"""

import json
import ollama
from utils import *

def execute_tool_call(call:dict) -> str:
    """
    Executes a tool function requested by the LLM with security guardrails.
    Parses the function name and arguments from the model's call object, validates
    that the tool exists, checks user authorization for sensitive/risky functions,
    and invokes the mapped Python function safely within an exception handler.

    Args:
        call (dict): The tool call dictionary payload returned by the Ollama API.
            Expected structure:
            {
                "function": {
                    "name": str,
                    "arguments": dict | str
                }
            }

    Returns:
        str: The raw string output of the executed tool function, or a clear error 
        message if execution fails, authorization is denied, or the tool is unknown.

    Side Effects:
        - May prompt the user via terminal (`confirm()`) if a risky tool is triggered.
    """
    name = call["function"]["name"]
    args = call["function"]["arguments"]
    #Converting the string to dict
    if isinstance(args, str):
        args = json.loads(args)

    func = TOOL_FUNCTIONS.get(name)
    if not func:
        return f"Error: unknown tool '{name}'"

    if name in RISKY_TOOLS:
        if not confirm(name, args):
            return f"User declined the '{name}' action. Do not retry it."

    try:
        #Since functions are treated as objects in python , we can store the name of the function in a variable and call that variable to call that function itself
        # The ** is for unpacking the dict
        return func(**args)
    except Exception as e:
        return f"Error running '{name}': {e}"


def chat_loop()->None:
    """
    Runs the main interactive Read Evaluate Interact Loop for the assistant.

    Initializes the local database and enters an infinite loop driving a 
    stateful command-line chat experience. Manages the full conversation 
    history array, routes tool execution requests back and forth with Ollama, 
    and prints formatted responses to stdout.

    Args:
        None

    Returns:
        None: Runs continuously until the user enters an exit command ('quit'/'exit').

    Side Effects:
        - Initializes the database via `db.init_db()`.
        - Reads user input directly from stdin via `input()`.
        - Prints output directly to stdout via `print()`.
        - Makes remote/local HTTP requests to the active Ollama API server instance.
    """
    print(f"SAGE is ready (using {MODEL}). Type 'quit' to exit.\n")
    db.init_db()
    #List to maintain a history of the chat so that ollama has context.
    messages = []

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit"):
            print("SAGE: Goodbye!")
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        response = ollama.chat(model=MODEL, messages=messages, tools=TOOLS)
        message = response["message"]
        messages.append(message)

        tool_calls = message.get("tool_calls")

        if tool_calls:
            for call in tool_calls:
                result = execute_tool_call(call)
                messages.append(
                    {
                        "role": "tool",
                        "content": result,
                    }
                )
            follow_up = ollama.chat(model=MODEL, messages=messages)
            final_message = follow_up["message"]
            messages.append(final_message)
            print(f"SAGE: {final_message['content']}")
        else:
            print(f"SAGE: {message['content']}")


if __name__ == "__main__":
    chat_loop()
