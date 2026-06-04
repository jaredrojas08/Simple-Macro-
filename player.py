import threading
import time
from typing import Any

from pynput import keyboard, mouse
from pynput.keyboard import Key, KeyCode
from pynput.mouse import Button


def str_to_key(s: str) -> Any:
    if s.startswith("<") and s.endswith(">"):
        return getattr(Key, s[1:-1])
    return KeyCode.from_char(s)


class MacroPlayer:
    def __init__(self):
        self._mouse = mouse.Controller()
        self._keyboard = keyboard.Controller()
        self._stop_flag = threading.Event()
        self._thread: threading.Thread | None = None
        self._current_loop = 0
        self._total_loops = 0

    @property
    def current_loop(self) -> int:
        return self._current_loop

    @property
    def total_loops(self) -> int:
        return self._total_loops

    def play(self, events: list[dict], loop: int = 1, speed: float = 1.0) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_flag.clear()
        self._total_loops = max(1, loop)
        self._current_loop = 0
        self._thread = threading.Thread(
            target=self._run, args=(events, loop, speed), daemon=True
        )
        self._thread.start()

    def stop(self) -> None:
        self._stop_flag.set()

    def wait(self) -> None:
        if self._thread is not None:
            self._thread.join()

    def is_playing(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def _run(self, events: list[dict], loop: int, speed: float) -> None:
        speed = max(0.01, speed)
        for i in range(max(1, loop)):
            self._current_loop = i + 1
            if self._stop_flag.is_set():
                return
            start = time.monotonic()
            for ev in events:
                target = start + (ev["t_ms"] / 1000.0) / speed
                while True:
                    remaining = target - time.monotonic()
                    if remaining <= 0:
                        break
                    if self._stop_flag.wait(min(remaining, 0.05)):
                        return
                self._apply(ev)

    def _apply(self, ev: dict) -> None:
        kind = ev["type"]
        if kind == "mouse_click":
            button = getattr(Button, ev["button"])
            self._mouse.position = (ev["x"], ev["y"])
            if ev["action"] == "press":
                self._mouse.press(button)
            else:
                self._mouse.release(button)
        elif kind == "key":
            key = str_to_key(ev["key"])
            if ev["action"] == "press":
                self._keyboard.press(key)
            else:
                self._keyboard.release(key)
