from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from config import AppConfig
from face_pipeline import FacePipeline
from memory_store import MemoryStore
from prompt_engine import PromptEngine
from speech_input import create_speech_input
from transport_bridge import PromptTransportBridge
from ui_overlay import OverlayRenderer


def build_paths() -> tuple[Path, Path, Path]:
    root = Path(__file__).resolve().parents[1]
    profile_path = root / "data" / "profiles.json"
    face_library_dir = root / "data" / "faces"
    memory_db_path = root / "data" / "memory.db"
    return profile_path, face_library_dir, memory_db_path


def run() -> None:
    cfg = AppConfig()
    profile_path, face_library_dir, memory_db_path = build_paths()

    pipeline = FacePipeline(
        scale_factor=cfg.detector_scale_factor,
        min_neighbors=cfg.detector_min_neighbors,
        min_size=cfg.detector_min_size,
        match_threshold=cfg.match_threshold,
        face_library_dir=face_library_dir,
    )
    prompter = PromptEngine(profile_path=profile_path)
    overlay = OverlayRenderer(cfg)
    memory = MemoryStore(db_path=memory_db_path)
    speech = create_speech_input(cfg)
    bridge = PromptTransportBridge(ws_uri=cfg.websocket_uri, enabled=cfg.websocket_enabled)
    bridge.start()

    cap = cv2.VideoCapture(cfg.camera_index)
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam. Check camera permissions and index.")

    print("EchoLens desktop PoC started")
    print(f"Speech mode: {cfg.speech_mode}")
    print("Keys: q=quit, t=capture transcript, s=send prompt to WebSocket")

    last_transcript: str | None = None
    retrieved_memory: list[str] = []
    latest_prompt = ""

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        detections = pipeline.detect(frame)
        labels: list[str] = []

        chosen_name: str | None = None
        chosen_score = 0.0

        for det in detections:
            match = pipeline.match(frame, det)
            if match.name:
                label = f"{match.name} ({match.score:.2f})"
            else:
                label = "Unknown"
            labels.append(label)

            if match.name and match.score > chosen_score:
                chosen_name = match.name
                chosen_score = match.score

        prompt = prompter.generate_prompt(
            person_name=chosen_name,
            memory_hits=retrieved_memory,
            latest_transcript=last_transcript,
        )
        latest_prompt = prompt

        cam_view = overlay.draw_camera_frame(frame, detections, labels)
        prompt_panel = overlay.draw_prompt_panel(prompt)
        composed = np.vstack([cam_view, prompt_panel])

        cv2.imshow("EchoLens Desktop PoC", composed)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("t"):
            transcript = speech.capture_once()
            if transcript:
                last_transcript = transcript
                memory.add_event(text=transcript, source="transcript", person_name=chosen_name)
                retrieved_memory = memory.retrieve_context(
                    person_name=chosen_name,
                    query_text=transcript,
                    limit=cfg.memory_retrieval_limit,
                )

        if key == ord("s") and latest_prompt:
            bridge.send_prompt(latest_prompt)
            print(f"[Bridge] Sent prompt: {latest_prompt}")

        if key == ord("q"):
            break

    cap.release()
    bridge.stop()
    memory.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run()
