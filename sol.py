import asyncio
import json

import websockets
import ssl
import certifi


def func(out, n, from_peg, to_peg):
    if n == 1:
        out.append((from_peg, to_peg))
    else:
        aux_peg = 3 - from_peg - to_peg
        func(out, n - 1, from_peg, aux_peg)
        out.append((from_peg, to_peg))
        func(out, n - 1, aux_peg, to_peg)


async def main():
    url = "wss://hanoi.littleorange.top/ws/hard"
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    async with websockets.connect(url, ssl=ssl_context) as websocket:
        data = await websocket.recv()
        print(data)
        n = json.loads(data)["n"]
        print(f"n: {n}")
        out = []
        func(out, n, 0, 2)
        for move in out:
            await websocket.send(json.dumps({
                "action": "move",
                "from": move[0],
                "to": move[1]
            }))
            data = await websocket.recv()
            print(data)


if __name__ == "__main__":
    asyncio.run(main())
