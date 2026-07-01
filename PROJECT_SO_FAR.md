# EchoLens: What We Have Built So Far

This is the real software-first base before hardware.

## Big Picture

We now have an end-to-end desktop prototype that simulates the core AR assistive loop:

1. Webcam sees a face.
2. System tries to identify who it is.
3. Prompt engine creates a memory cue.
4. Conversation snippets are stored and retrieved for context.
5. Prompt can be streamed to a simulated device receiver over WebSocket.

That means we are no longer just testing visuals. We are testing behavior and data flow, which is exactly what we need before firmware and glasses hardware arrive.

## What Is Working Right Now

- Face detection and baseline face matching from local images.
- High-contrast overlay rendering designed for readability.
- Profile-aware prompt generation.
- Local memory database with retrieval (SQLite FTS5).
- Transcript-driven context updates.
- Prompt streaming bridge to a simulated ESP32 receiver.
- Config-driven architecture so features can be swapped without rewriting everything.

## Why This Is a Strong Foundation

- Modular components: detection, memory, prompting, speech, transport are separate.
- Hardware-ready interfaces: output transport is already abstracted.
- Iteration speed: we can test UX and logic daily without waiting on physical builds.
- Risk reduction: we can validate data quality and prompt behavior before constraints from embedded devices.

## New Starter Added For Next Step

We added a speech input foundation that supports two modes:

- Manual mode (stable default).
- Whisper mode (starter path for real mic transcription).

Whisper mode is intentionally optional so the core app stays easy to run.

## Honest Current Gaps

- Face matching is baseline quality, not clinical-grade recognition.
- Speech path is a starter, not yet optimized for noisy real-world use.
- No diarization yet (who said what).
- No final iPhone bridge app yet.
- No firmware rendering loop yet.

## Immediate Next Build Targets

1. Replace fixed-length speech capture with push-to-talk and VAD.
2. Add confidence thresholds before writing transcript to memory.
3. Add retrieval ranking improvements (embeddings + recency weighting).
4. Define one transport packet schema used by desktop, mobile, and firmware.

## Bottom Line

This is now a real software platform, not just a demo script. We have enough structure to build fast and plug hardware in later with minimal refactor.
