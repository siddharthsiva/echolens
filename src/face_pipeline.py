from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


@dataclass(frozen=True)
class Detection:
    x: int
    y: int
    w: int
    h: int


@dataclass(frozen=True)
class MatchResult:
    name: str | None
    score: float


class FacePipeline:
    def __init__(
        self,
        scale_factor: float,
        min_neighbors: int,
        min_size: tuple[int, int],
        match_threshold: float,
        face_library_dir: Path,
    ) -> None:
        self.detector = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self.scale_factor = scale_factor
        self.min_neighbors = min_neighbors
        self.min_size = min_size
        self.match_threshold = match_threshold
        self.known_face_vectors: list[np.ndarray] = []
        self.known_face_names: list[str] = []
        self._load_face_library(face_library_dir)

    def _load_face_library(self, face_library_dir: Path) -> None:
        if not face_library_dir.exists():
            return

        image_paths = [
            p for p in face_library_dir.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"}
        ]

        for image_path in image_paths:
            image = cv2.imread(str(image_path))
            if image is None:
                continue

            detections = self.detect(image)
            if not detections:
                continue

            largest = max(detections, key=lambda d: d.w * d.h)
            face_roi = self._crop(image, largest)
            vector = self._vectorize(face_roi)
            if vector is None:
                continue

            self.known_face_vectors.append(vector)
            self.known_face_names.append(image_path.stem)

    def detect(self, frame: np.ndarray) -> list[Detection]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        found = self.detector.detectMultiScale(
            gray,
            scaleFactor=self.scale_factor,
            minNeighbors=self.min_neighbors,
            minSize=self.min_size,
        )
        return [Detection(int(x), int(y), int(w), int(h)) for x, y, w, h in found]

    def match(self, frame: np.ndarray, detection: Detection) -> MatchResult:
        if not self.known_face_vectors:
            return MatchResult(name=None, score=0.0)

        face_roi = self._crop(frame, detection)
        vector = self._vectorize(face_roi)
        if vector is None:
            return MatchResult(name=None, score=0.0)

        best_score = -1.0
        best_idx = -1

        for i, known in enumerate(self.known_face_vectors):
            score = float(np.dot(vector, known))
            if score > best_score:
                best_score = score
                best_idx = i

        if best_score < self.match_threshold or best_idx < 0:
            return MatchResult(name=None, score=max(best_score, 0.0))

        return MatchResult(name=self.known_face_names[best_idx], score=best_score)

    def _crop(self, frame: np.ndarray, detection: Detection) -> np.ndarray:
        return frame[detection.y : detection.y + detection.h, detection.x : detection.x + detection.w]

    @staticmethod
    def _vectorize(face_roi: np.ndarray) -> np.ndarray | None:
        if face_roi.size == 0:
            return None

        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (64, 64), interpolation=cv2.INTER_AREA)
        normalized = resized.astype(np.float32) / 255.0
        flat = normalized.reshape(-1)

        norm = np.linalg.norm(flat)
        if norm < 1e-8:
            return None
        return flat / norm
