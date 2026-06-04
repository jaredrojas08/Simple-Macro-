import platform
import threading
import time
from typing import Any

from pynput import keyboard, mouse

# pynput keyboard.Listener SIGTRAPs on macOS 14+ (TSMGetInputSourceProperty
# called off main thread). GlobalHotKeys is fine.
KEYBOARD_LISTENER_SAFE = platform.system() != "Darwin"


def key_to_str(key: Any) -> str:
    try:
        char = key.char
        if char is not None:
            return char
    except AttributeError:
        pass
    return f"<{key.name}>"


class MacroRecorder:
    def __init__(
        self,
        ignore_keys: set[str] | None = None,
        record_keyboard: bool | None = None,
    ):
        self._events: list[dict] = []
        self._lock = threading.Lock()
        self._start_time: float | None = None
        self._mouse_listener: mouse.Listener | None = None
        self._kb_listener: keyboard.Listener | None = None
        self._ignore_keys = ignore_keys or set()
        self._record_keyboard = (
            KEYBOARD_LISTENER_SAFE if record_keyboard is None else record_keyboard
        )

    @property
    def keyboard_enabled(self) -> bool:
        return self._record_keyboard

    def start(self) -> None:
        self._events = []
        self._start_time = time.monotonic()
        self._mouse_listener = mouse.Listener(on_click=self._on_click)
        self._mouse_listener.start()
        if self._record_keyboard:
            self._kb_listener = keyboard.Listener(
                on_press=self._on_press, on_release=self._on_release
            )
            self._kb_listener.start()

    def stop(self) -> None:
        if self._mouse_listener is not None:
            self._mouse_listener.stop()
            self._mouse_listener = None
        if self._kb_listener is not None:
            self._kb_listener.stop()
            self._kb_listener = None

    def events(self) -> list[dict]:
        with self._lock:
            return list(self._events)

    def _now_ms(self) -> int:
        assert self._start_time is not None
        return int((time.monotonic() - self._start_time) * 1000)

    def _record(self, event: dict) -> None:
        with self._lock:
            self._events.append(event)

    def _on_click(self, x: int, y: int, button: Any, pressed: bool) -> None:
        self._record(
            {
                "type": "mouse_click",
                "t_ms": self._now_ms(),
                "button": button.name,
                "x": x,
                "y": y,
                "action": "press" if pressed else "release",
            }
        )

    def _on_press(self, key: Any) -> None:
        s = key_to_str(key)
        if s in self._ignore_keys:
            return
        self._record(
            {"type": "key", "t_ms": self._now_ms(), "key": s, "action": "press"}
        )

    def _on_release(self, key: Any) -> None:
        s = key_to_str(key)
        if s in self._ignore_keys:
            return
        self._record(
            {"type": "key", "t_ms": self._now_ms(), "key": s, "action": "release"}
        )
