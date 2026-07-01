# EchoLens Software-First Starter

This repository contains a software-first desktop proof of concept for EchoLens.
It lets you test the core flow before any hardware exists:

- Webcam capture
- Face detection
- Basic identity matching from local face images
- AR-style high-contrast memory prompt overlay
- Local memory retrieval (SQLite FTS5)
- Prompt transport over WebSocket (ESP32 bridge simulation)

## 1) Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   pip install -r requirements.txt

Optional speech-to-text starter (Whisper mode):

  pip install -r requirements-optional-stt.txt

## 2) Add Known Faces

Put one clear face image per person into:

- data/faces/John.jpg
- data/faces/Maya.jpg

The filename becomes the person name shown on screen.

## 3) Update Memory Profiles

Edit data/profiles.json.

Example:

{
  "John": {
    "relation": "son",
    "last_topic": "weekend lunch with family"
  }
}

## 4) Run

From repo root:

python src/main.py

Keys:

- q: quit
- t: capture transcript (manual or Whisper mode)
- s: send current prompt to WebSocket bridge

Speech mode is configured in src/config.py:

- speech_mode = "manual" (default)
- speech_mode = "whisper" (records mic audio for a few seconds)

## 5) Optional Prompt Receiver (Simulated ESP32)

Start this in another terminal:

python src/dev_prompt_receiver.py

Then press s in the main app to stream prompts to ws://127.0.0.1:8765.

## Notes

- Matching currently uses a lightweight visual vector baseline. It is enough for prototyping UX and data flow, but not production-grade recognition.
- Conversation snippets are stored in data/memory.db and retrieved with SQLite FTS5 for context-aware prompts.
- This project is modular, so you can swap in:
  - Real speech-to-text (Whisper/on-device iOS)
  - Stronger embedding-based retrieval
  - USB-C/BLE transport to firmware display pipeline
