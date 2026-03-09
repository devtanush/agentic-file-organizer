# 🗂️ Agentic File Organizer

An AI-powered file organizer that runs in your system tray. Select any folder and it automatically sorts your files into a clean, logical structure using an LLM.

## Features

- LLM-powered organization with smart folder taxonomy
- Undo/rollback — every session is saved as a manifest
- Recursive — handles nested folders and subdirectories
- Confirmation dialogue before any files are moved
- System tray app with global hotkey (`Ctrl+Shift+O`)
- Retry logic + coverage check — every file gets assigned

## Project Structure
```
agentic-file-organizer/
  app.py                  # System tray entry point
  main.py                 # CLI entry point
  agent_state.py          # Shared state definition
  nodes/
    list_directory.py     # Recursively scans target folder
    organizer.py          # LLM plan generation
    executor.py           # Moves files, saves manifest
    confirm.py            # CLI confirmation step
    undo.py               # Rollback from manifest
  utils/
    llm_client.py         # OpenAI-compatible client
    progress.py           # CLI progress bar
```

## Setup

1. Clone the repo
```bash
git clone https://github.com/yourusername/agentic-file-organizer.git
cd agentic-file-organizer
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Configure your API key
```bash
cp config.example.json config.json
# Edit config.json with your API key and base URL
```

4. Run
```bash
# System tray app
python app.py

# CLI
python main.py

# Undo last organization
python main.py undo
```

## Building the exe
```bash
pip install pyinstaller
pyinstaller FileOrganizer.spec
```

The exe will be in `dist/`. Place `config.json` next to it.

## How it works

1. Scans the selected folder recursively
2. Sends file list to LLM with organization rules
3. LLM returns a JSON plan (folders to create + files to move)
4. Coverage check ensures every file is assigned
5. User confirms, files are moved, manifest is saved for undo

## Requirements
```
openai
pystray
keyboard
pillow
pyinstaller
```
---

<sub>Built by [@tanushbuilds](https://github.com/tanushbuilds) · 14 year old developer</sub>
