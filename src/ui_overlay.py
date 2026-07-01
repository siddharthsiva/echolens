from __future__ import annotations

import cv2
import numpy as np

from config import AppConfig
from face_pipeline import Detection


class OverlayRenderer:
    def __init__(self, cfg: AppConfig) -> None:
        self.cfg = cfg

    def draw_camera_frame(
        self,
        frame: np.ndarray,
        detections: list[Detection],
        labels: list[str],
    ) -> np.ndarray:
        canvas = cv2.resize(frame, (self.cfg.display_width, self.cfg.display_height))

        sx = self.cfg.display_width / frame.shape[1]
        sy = self.cfg.display_height / frame.shape[0]

        for det, label in zip(detections, labels):
            x1 = int(det.x * sx)
            y1 = int(det.y * sy)
            x2 = int((det.x + det.w) * sx)
            y2 = int((det.y + det.h) * sy)

            cv2.rectangle(canvas, (x1, y1), (x2, y2), (0, 255, 255), self.cfg.line_thickness)
            cv2.putText(
                canvas,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                self.cfg.font_scale,
                (255, 255, 255),
                self.cfg.line_thickness,
                cv2.LINE_AA,
            )

        return canvas

    def draw_prompt_panel(self, prompt: str) -> np.ndarray:
        panel = np.zeros((self.cfg.prompt_panel_height, self.cfg.display_width, 3), dtype=np.uint8)
        panel[:] = (8, 12, 8)

        lines = self._wrap_text(prompt, width=56)
        y = 45

        for line in lines[:3]:
            cv2.putText(
                panel,
                line,
                (20, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (80, 255, 80),
                2,
                cv2.LINE_AA,
            )
            y += 44

        cv2.rectangle(panel, (8, 8), (self.cfg.display_width - 8, self.cfg.prompt_panel_height - 8), (80, 255, 80), 1)
        return panel

    @staticmethod
    def _wrap_text(text: str, width: int) -> list[str]:
        words = text.split()
        if not words:
            return [""]

        lines: list[str] = []
        current = words[0]

        for word in words[1:]:
            if len(current) + 1 + len(word) <= width:
                current = f"{current} {word}"
            else:
                lines.append(current)
                current = word

        lines.append(current)
        return lines
