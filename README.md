# SAGE — Search, Assist, Guide, Execute

A voice-activated personal assistant that runs entirely on your own machine using
[Ollama](https://ollama.com) and a local open-source model. No API keys, no cloud
LLM costs — everything runs locally except for speech-to-text (free Google Web
Speech API) and web search (DuckDuckGo).

## Features

- 🎙️ **Always-listening voice mode with a wake word** — say "Sage" (or close
  mishearings like "say"/"saje"/"seij") before a command; everything else is ignored
- 📝 **Reminders** — add, list, and delete (with confirmation before anything changes)
- 📁 **File search** — find files by name under any directory
- 🌐 **Web search** — quick summarized results via DuckDuckGo
- 💬 **Plain chat** — anything that doesn't need a tool just gets answered directly

## Why local instead of a cloud API?

Runs on [Ollama](https://ollama.com) with a local model instead of paid APIs, to 
keep it completely free to run. The trade-off: local models — especially small 
ones — are noticeably less reliable at tool-calling than frontier cloud models.

## Project structure

```
sage/
├── setup.sh                Installs all the required dependencies like ollama, model, virtual env etc.
├── main.py                Original text-based main loop
├── main_voice.py           Always-listening voice main loop — the primary way to run SAGE
├── voice.py                  Mic input (speech-to-text) + spoken output (text-to-speech)
├── utils.py                    Tool schemas, tool functions, model config, RISKY_TOOLS
├── db.py                         SQLite storage layer for reminders
├── test_connection.py                  Sanity check: can Python reach your local Ollama server?
├── test_tool_calling.py                  Isolated tool-calling reliability test (dummy tools only)
└── sage.db                                 SQLite database (created automatically on first run)
```

## Setup

Look up which ollama MODEL best suits your laptop/computer specs by querying it
to any LLM.Update the variable MODEL in setup.sh before running it.
Run the setup script — it installs Ollama (if needed), pulls MODEL (if needed),
creates a virtual environment, and installs all Python dependencies:

```bash
chmod +x setup.sh
./setup.sh
```

Then activate the virtual environment (this step can't be automated by the script
itself — activation only persists in your current shell):
```bash
source venv/bin/activate
```

> `pyaudio` can be finicky on Linux and may fail during setup. If it does:
> ```bash
> sudo apt install portaudio19-dev python3-pyaudio
> source venv/bin/activate
> pip install pyaudio
> ```

## Running SAGE

**Voice mode** (primary way to use it — always-listening, wake word gated):
```bash
python main_voice.py
```
Say **"Sage, <your request>"** to give a command. Say "quit", "exit", or "stop
listening" anywhere in a sentence to end the session.

**Text mode**(Secondary mode also available, which does the same thing as voice mode):
```bash
python main.py
```
The text mode does not require you to type **SAGE** before every query.Simpy type in 
the prompt and SAGE will answer and cater to your query.

## Troubleshooting

If `main_voice.py` doesn't run smoothly — errors out, hangs, or just behaves oddly —
don't try to debug the whole thing at once. Run the individual pieces on their own to
narrow down where the problem actually is:

1. **Is Ollama reachable at all?**
   ```bash
   python test_connection.py
   ```
   If this fails, the problem is Ollama itself — check it's running (`ollama list`
   should work in your terminal) and that `qwen2.5:3b` is pulled.

2. **Is tool-calling working?**
   ```bash
   python test_tool_calling.py
   ```
   Tests the model's ability to call tools in isolation, no mic/voice involved. If
   this misbehaves, the issue is with the model or your Ollama setup, not voice.

3. **Does the storage layer work?**
   ```bash
   python db.py
   ```
   Runs a standalone add/list/delete test against `sage.db`, no LLM or mic involved.
   If this fails, it's a SQLite/file-permissions issue, not a voice or model issue.

4. **Is the microphone/speaker working at all?**
   ```bash
   python voice.py
   ```
   Calibrates for ambient noise, listens for one phrase, transcribes it, and speaks
   it back. If this fails or hangs, the problem is your mic/audio setup
   (`pyaudio`/ALSA/JACK), not the LLM or tools.

Once each piece works on its own, `main_voice.py` combining all of them should work
too. If a specific piece fails, that error message tells you exactly which part of
the stack (Ollama, model, storage, tools, or audio) needs fixing.

## Model choice

Started with `qwen2.5:0.5b` for speed, but testing (`test_tool_calling.py`) showed
it was unreliable — it hallucinated tool calls on unrelated questions and
inconsistently skipped calls it should have made, with results varying between runs
of the exact same prompts.

Moved to `qwen2.5:3b`, which is meaningfully better but still misfires roughly 1 in 7
times on ambiguous cases (this improved further once a second dummy tool was added to
the test, ruling out "only one tool available" bias as part of the problem). Rather
than chasing a bigger model — which would be noticeably slower the design leans
 on a safety net instead:

- **Read-only tools** (`list_reminders`, `search_files`, `web_search`) execute
  immediately, since a wrong call is low-stakes.
- **State-changing tools** (`add_reminder`, `delete_reminder`) always require a typed
  `y/n` confirmation before executing — including in voice mode, where confirmation is
  deliberately kept as text input rather than spoken, so a misheard "yes/no" can't
  accidentally trigger a destructive action.

## Known limitations

- Local TTS voice quality is capped by `espeak-ng` (what `pyttsx3` uses on Linux) —
  it's a formant-synthesis engine, so every available voice/accent still sounds
  synthetic. Genuinely natural speech would require a cloud TTS API (breaks the
  zero-cost design) or a different local engine like Festival + MBROLA.
- Speech-to-text requires internet (uses Google's free Web Speech API)
- `qwen2.5:3b` still has a non-trivial tool-call error rate — mitigated, not
  eliminated, by the confirmation-gating design above

