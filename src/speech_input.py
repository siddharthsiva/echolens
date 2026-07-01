from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from config import AppConfig


class SpeechInput(Protocol):
    def capture_once(self) -> str | None:
        ...


class ManualSpeechInput:
    def capture_once(self) -> str | None:
        print("\nType transcript text and press Enter (leave empty to skip):")
        text = input("Transcript> ").strip()
        if not text:
            return None
        return text


class WhisperSpeechInput:
    def __init__(self, model_name: str, sample_rate: int, duration_sec: int) -> None:
        self.model_name = model_name
        self.sample_rate = sample_rate
        self.duration_sec = duration_sec
        self._model = None

    def capture_once(self) -> str | None:
        try:
            import numpy as np
            import sounddevice as sd
            import whisper
        except ImportError:
            print("[Speech] Whisper mode dependencies are missing. Falling back to manual mode.")
            return ManualSpeechInput().capture_once()

        if self._model is None:
            print(f"[Speech] Loading Whisper model: {self.model_name}")
            self._model = whisper.load_model(self.model_name)

        print(
            f"\n[Speech] Recording {self.duration_sec}s audio at {self.sample_rate} Hz."
        )
        print("[Speech] Please speak now...")

        recording = sd.rec(
            int(self.duration_sec * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
        )
        sd.wait()

        audio = np.squeeze(recording)
        result = self._model.transcribe(audio, fp16=False)
        text = str(result.get("text", "")).strip()

        if not text:
            print("[Speech] No transcript detected.")
            return None
        print(f"[Speech] Transcript: {text}")
        return text


def create_speech_input(cfg: AppConfig) -> SpeechInput:
    mode = cfg.speech_mode.strip().lower()
    if mode == "whisper":
        return WhisperSpeechInput(
            model_name=cfg.whisper_model,
            sample_rate=cfg.whisper_sample_rate,
            duration_sec=cfg.whisper_duration_sec,
        )
    return ManualSpeechInput()
