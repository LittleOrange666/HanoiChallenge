import asyncio
import json
import time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import os

app = FastAPI()

# Mount frontend files
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# Templates for HTML rendering
templates = Jinja2Templates(directory="../frontend")

# Game configurations
CONFIG = {
    "easy": {
        "n": 5,
        "time_limit": 120,
        "flag": "FLAG{hanoi_easy_0w3xv9atCzswLBJyHFcV}"
    },
    "medium": {
        "n": 8,
        "time_limit": 120,
        "flag": "FLAG{hanoi_medium_8NZggy4vzPTud4WeLAxv}"
    },
    "hard": {
        "n": 8,
        "time_limit": 30,
        "flag": "FLAG{hanoi_hard_7BrBETB3KPTqDRqni2nh}"
    }
}


class GameSession:
    def __init__(self, difficulty: str, custom_n: int = 5):
        self.difficulty = difficulty
        if difficulty == "custom":
            self.n = custom_n
            self.time_limit = -1
            self.flag = None
        else:
            self.n = CONFIG[difficulty]["n"]
            self.time_limit = CONFIG[difficulty]["time_limit"]
            self.flag = CONFIG[difficulty]["flag"]

        # State: array of 3 arrays representing pegs
        # Peg 0 has disks n, n-1, ..., 1 (where 1 is smallest on top)
        self.reset()

    def reset(self):
        self.pegs = [list(range(self.n, 0, -1)), [], []]
        self.start_time = time.time()

    def is_valid_move(self, from_peg: int, to_peg: int) -> bool:
        if from_peg < 0 or from_peg > 2 or to_peg < 0 or to_peg > 2:
            return False
        if not self.pegs[from_peg]:
            return False
        if self.pegs[to_peg] and self.pegs[from_peg][-1] > self.pegs[to_peg][-1]:
            return False
        return True

    def move(self, from_peg: int, to_peg: int):
        disk = self.pegs[from_peg].pop()
        self.pegs[to_peg].append(disk)

    def check_win(self) -> bool:
        # Win if all disks are on the last peg
        return len(self.pegs[2]) == self.n

    def get_time_left(self) -> float:
        if self.time_limit == -1:
            return time.time() - self.start_time
        return max(0, self.time_limit - (time.time() - self.start_time))

    def get_state(self):
        return {
            "pegs": self.pegs,
            "time_left": self.get_time_left()
        }


@app.get("/easy", response_class=HTMLResponse)
async def easy_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "difficulty": "easy"})


@app.get("/medium", response_class=HTMLResponse)
async def medium_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "difficulty": "medium"})


@app.get("/hard", response_class=HTMLResponse)
async def hard_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "difficulty": "hard"})


@app.get("/custom", response_class=HTMLResponse)
async def custom_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "difficulty": "custom"})


@app.get("/", response_class=HTMLResponse)
async def root_page(request: Request):
    return templates.TemplateResponse("root.html", {"request": request})


@app.websocket("/ws/{difficulty}")
async def websocket_endpoint(websocket: WebSocket, difficulty: str, n: int = 5):
    if difficulty not in CONFIG and difficulty != "custom":
        await websocket.close(code=1003)
        return

    await websocket.accept()
    session = GameSession(difficulty, custom_n=n)

    # Send initial state
    await websocket.send_json({
        "type": "init",
        "n": session.n,
        "time_limit": session.time_limit,
        "state": session.get_state()
    })

    try:
        while True:
            # Check timeout periodically (could also be checked on every message)
            time_left = session.get_time_left()
            if session.time_limit != -1 and time_left <= 0 and not session.check_win():
                await websocket.send_json({
                    "type": "timeout",
                    "message": "Time is up! Game over."
                })
                # wait for reset

            # Use wait_for to allow timeout checking
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=1.0)
            except asyncio.TimeoutError:
                continue

            msg = json.loads(data)
            action = msg.get("action")

            if action == "reset":
                session.reset()
                await websocket.send_json({
                    "type": "init",
                    "n": session.n,
                    "time_limit": session.time_limit,
                    "state": session.get_state()
                })
                continue

            if action == "sync":
                await websocket.send_json({
                    "type": "sync",
                    "state": session.get_state()
                })
                continue

            if action == "move":
                if session.time_limit != -1 and session.get_time_left() <= 0:
                    await websocket.send_json({
                        "type": "timeout",
                        "message": "Time is up! Game over."
                    })
                    continue

                from_peg = msg.get("from")
                to_peg = msg.get("to")

                if session.is_valid_move(from_peg, to_peg):
                    session.move(from_peg, to_peg)

                    if session.check_win():
                        if session.difficulty == "custom":
                            await websocket.send_json({
                                "type": "win",
                                "flag": "Practice completed!",
                                "state": session.get_state()
                            })
                        else:
                            await websocket.send_json({
                                "type": "win",
                                "flag": session.flag,
                                "state": session.get_state()
                            })
                    else:
                        await websocket.send_json({
                            "type": "sync",
                            "state": session.get_state()
                        })
                else:
                    await websocket.send_json({
                        "type": "invalid",
                        "state": session.get_state()
                    })

    except WebSocketDisconnect:
        print(f"Client disconnected from {difficulty}")
