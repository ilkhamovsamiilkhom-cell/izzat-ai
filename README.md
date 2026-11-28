# Izzat AI

A local macOS voice assistant written for Python 3.9+. Speech recognition uses
PocketSphinx offline, speech output uses macOS `say`, and general questions go
to a local Ollama server. No cloud API is used.

## Setup (macOS Apple Silicon)

1. Install Python 3.9 or newer and [Ollama](https://ollama.com/download/mac).
2. Install PortAudio, required to build/use PyAudio:

   ```sh
   brew install portaudio
   ```

3. From this project folder, create and activate a virtual environment and
   install the Python packages:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

4. Download a local Ollama model and start the Ollama server:

   ```sh
   ollama pull llama3.2
   ollama serve
   ```

   Keep Ollama running in a terminal. If you prefer `qwen2.5`, pull it with
   `ollama pull qwen2.5` and set `DEFAULT_MODEL` in `brain.py` to `qwen2.5`.

5. Allow microphone access for the app running Python (Terminal or VS Code),
   then start the assistant:

   ```sh
   python main.py
   ```

Say **“Izzat”** or **“Hey Izzat”** to wake the assistant, then speak a command.
It can tell the time, open Safari, VS Code, or Terminal, and send other
questions to Ollama. Say **“stop”** after the wake word or press Ctrl+C to exit.

## Notes

- Speech recognition is offline. If the microphone is unavailable, check macOS
  Privacy & Security → Microphone permissions. If PocketSphinx is unavailable,
  reinstall the dependencies in the active virtual environment.
- PocketSphinx uses its built-in English model by default, so English speech is
  the most reliable for wake-word and command recognition.
- Only the listed applications can be opened; spoken text is never run as a
  shell command.
- Ollama must be running locally and the selected model must be downloaded
  before asking general questions.
