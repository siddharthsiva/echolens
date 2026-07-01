from __future__ import annotations

import json
from pathlib import Path


class PromptEngine:
    def __init__(self, profile_path: Path) -> None:
        self.profile_path = profile_path
        self.profiles = self._load_profiles()

    def _load_profiles(self) -> dict[str, dict[str, str]]:
        if not self.profile_path.exists():
            return {}
        with self.profile_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return {str(k): dict(v) for k, v in data.items()}

    def generate_prompt(
        self,
        person_name: str | None,
        memory_hits: list[str] | None = None,
        latest_transcript: str | None = None,
    ) -> str:
        if not person_name:
            if latest_transcript:
                return f"Listening: {latest_transcript}"
            return "Scanning for familiar faces..."

        person = self.profiles.get(person_name)
        if not person:
            base = f"Face detected: {person_name}. No memory profile yet."
        else:
            relation = person.get("relation", "known contact")
            topic = person.get("last_topic", "recent conversation")
            base = f"This is your {relation}, {person_name}. Last time: {topic}."

        parts = [base]

        if latest_transcript:
            parts.append(f"Now hearing: {latest_transcript}")

        if memory_hits:
            parts.append(f"Related memory: {memory_hits[0]}")

        return " ".join(parts)
