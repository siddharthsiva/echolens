from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    camera_index: int = 0
    detector_scale_factor: float = 1.2
    detector_min_neighbors: int = 5
    detector_min_size: tuple[int, int] = (80, 80)
    match_threshold: float = 0.88
    display_width: int = 960
    display_height: int = 540
    prompt_panel_height: int = 180
    font_scale: float = 0.9
    line_thickness: int = 2
    memory_retrieval_limit: int = 3
    websocket_enabled: bool = True
    websocket_uri: str = "ws://127.0.0.1:8765"
    speech_mode: str = "manual"
    whisper_model: str = "base"
    whisper_sample_rate: int = 16000
    whisper_duration_sec: int = 4
