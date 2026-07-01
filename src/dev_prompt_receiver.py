from __future__ import annotations

import asyncio

import websockets


async def handler(socket: websockets.ServerConnection) -> None:
    async for message in socket:
        print(f"[PromptReceiver] {message}")


async def main() -> None:
    server = await websockets.serve(handler, "127.0.0.1", 8765)
    print("Prompt receiver listening on ws://127.0.0.1:8765")
    await server.wait_closed()


if __name__ == "__main__":
    asyncio.run(main())
