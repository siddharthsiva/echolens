from __future__ import annotations

import asyncio
import threading
from queue import Empty, Queue

import websockets


class PromptTransportBridge:
    def __init__(self, ws_uri: str, enabled: bool) -> None:
        self.ws_uri = ws_uri
        self.enabled = enabled
        self._queue: Queue[str] = Queue(maxsize=100)
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if not self.enabled or self._thread is not None:
            return

        self._thread = threading.Thread(target=self._runner, daemon=True)
        self._thread.start()

    def send_prompt(self, prompt: str) -> None:
        if not self.enabled:
            return

        if self._queue.full():
            try:
                self._queue.get_nowait()
            except Empty:
                pass

        self._queue.put(prompt)

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2)

    def _runner(self) -> None:
        asyncio.run(self._loop())

    async def _loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                async with websockets.connect(self.ws_uri, open_timeout=2) as ws:
                    while not self._stop_event.is_set():
                        try:
                            payload = self._queue.get(timeout=0.2)
                        except Empty:
                            await asyncio.sleep(0.05)
                            continue

                        await ws.send(payload)
            except Exception:
                await asyncio.sleep(1.0)
