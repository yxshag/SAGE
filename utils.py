#!/usr/bin/env python3

"""
==============================================================================================
Author:         yxshag
Created:        14-07-2026
GitHub:         https://github.com/yxshag

Project:        SAGE-Search , Assist, Guide, Execute
File:           utils.py
Description:    Utility Storage: this file is present to keep all the utils available at hand 
                for the project to import and use in any file within the scope of this project.
==============================================================================================
"""
from datetime import datetime
import random
import db
from pathlib import Path
from ddgs import DDGS

#Choose whichever models you want to enable

MODEL = "qwen2.5:3b"

#Tool arrays compatible with ollama

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_reminder",
            "description": "Add a new reminder with text and a time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "What to be reminded about"},
                    "remind_at": {
                        "type": "string",
                        "description": "When to be reminded, e.g. '2026-07-20 18:00' or 'tomorrow 5pm'",
                    },
                },
                "required": ["text", "remind_at"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_reminders",
            "description": "List all current reminders.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_reminder",
            "description": "Delete a reminder by its id number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reminder_id": {"type": "integer", "description": "The id of the reminder to delete"}
                },
                "required": ["reminder_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Search for files by name under a directory. Defaults to home directory if none given.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Filename or partial filename to search for"},
                    "directory": {"type": "string", "description": "Directory to search under (optional)"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web and return a summary of results.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "What to search for"}},
                "required": ["query"],
            },
        },
    },
]


#AVAILABLE TOOLS

def get_current_time():
    now = datetime.now().strftime("%I:%M %p")
    return f"The current time is {now}."

def flip_a_coin():
    return f"The coin landed on: {random.choice(['Heads', 'Tails'])}"

def _add_reminder(text, remind_at):
    new_id = db.add_reminder(text, remind_at)
    return f"Reminder added (id {new_id}): '{text}' at {remind_at}"


def _list_reminders():
    reminders = db.list_reminders()
    if not reminders:
        return "You have no reminders."
    lines = [f"[{r['id']}] {r['text']} @ {r['remind_at']}" for r in reminders]
    return "\n".join(lines)


def _delete_reminder(reminder_id):
    success = db.delete_reminder(reminder_id)
    return f"Reminder {reminder_id} deleted." if success else f"No reminder with id {reminder_id} found."




def confirm(tool_name: str, args: dict) -> bool:
    """Manual Override for functions that might change something permanently."""
    print(f"\n[SAGE wants to: {tool_name}({args})]")
    answer = input("Confirm? (y/n): ").strip().lower()
    return answer == "y"


def search_files(query: str, directory: str = None) -> str:
    """
    Search for files matching a query string under a target directory.

    Recursively scans the target directory (or the user's home directory if none
    is specified) for files whose names contain the query string. Caps the total
    matches returned at 15 and handles access permission errors by simply ignoring them.

    Args:
        query (str): The search substring or filename to match against.
            Comparison is case-insensitive.
        directory (str, optional): The path to the root directory to search under.
            Supports path expansion. Defaults to None (home dir).

    Returns:
        str: A formatted string summarizing the operation:
            - An error message if the specified directory does not exist.
            - A notice if no files matched the search query.
            - A newline-delimited list of matching file paths (up to 15 max).
    """
    search_root = Path(directory).expanduser() if directory else Path.home()
    if not search_root.exists():
        return f"Directory '{search_root}' does not exist."
 
    matches = []
    query_lower = query.lower()
 
    try:
        for path in search_root.rglob("*"):
            if query_lower in path.name.lower():
                matches.append(str(path))
            if len(matches) >= 15:
                break
    except PermissionError:
        pass 
    if not matches:
        return f"No files matching '{query}' found under {search_root}."
 
    return f"Found {len(matches)} match(es):\n" + "\n".join(matches)
 
 
def web_search(query: str) -> str:
    """
    Perform a web search using DuckDuckGo and return top results.

    Queries DuckDuckGo (without requiring an API key) for up to 5 web results
    matching the query. Formats each result's title and body snippet into a 
    human-readable summary.

    Args:
        query (str): The search topic or phrase to look up online.

    Returns:
        str: A formatted string containing:
            - An error message if the search operation fails.
            - A notice if no web results were returned.
            - A bulleted summary of top titles and snippet excerpts.
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
    except Exception as e:
        return f"Web search failed: {e}"
 
    if not results:
        return f"No web results found for '{query}'."
 
    formatted = []
    for r in results:
        title = r.get("title", "")
        body = r.get("body", "")
        formatted.append(f"- {title}: {body}")
 
    return f"Top results for '{query}':\n" + "\n".join(formatted)
 
 



#TOOLS FUNCTIONING[mapping the tools to the user defined function]
#Inteded to help LLM with the user requests

TOOL_FUNCTIONS = {
    "add_reminder": _add_reminder,
    "list_reminders": _list_reminders,
    "delete_reminder": _delete_reminder,
    "search_files": search_files,
    "web_search": web_search,
}

#Tools that need mandatory manual override(for safety reasons)

RISKY_TOOLS = {"add_reminder", "delete_reminder"}

#Wake word variations
#The reason we need multiple wake word variants is because the voice to text might not precisely convert the word to text, so sometimes the wake word said is sage
#but what is recorded is say or saje etc.
WAKE_WORD_VARIANTS = ("sage", "say", "saje", "seij", "search", "change", "set", "sehat")