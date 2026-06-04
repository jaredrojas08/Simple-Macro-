import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from macro_io import load, save
from player import MacroPlayer
from recorder import MacroRecorder

UI_CLICK_TRIM_MS = 250


def _trim_ui_clicks(events: list[dict]) -> list[dict]:
    if not events:
        return events
    last_t = events[-1]["t_ms"]
    return [
        e
        for e in events
        if e["type"] != "mouse_click"
        or (e["t_ms"] > UI_CLICK_TRIM_MS and last_t - e["t_ms"] > UI_CLICK_TRIM_MS)
    ]


class MacroUI:
    def __init__(self, recorder: MacroRecorder, player: MacroPlayer):
        self.recorder = recorder
        self.player = player

        self.root = tk.Tk()
        self.root.title("Macro Recorder")
        self.root.geometry("420x440")
        self.root.resizable(False, False)

        self.name_var = tk.StringVar(value="my_macro")
        self.loop_var = tk.StringVar(value="1")
        self.speed_var = tk.StringVar(value="1.0")
        self.loop_forever_var = tk.BooleanVar(value=False)
        self.record_btn_var = tk.StringVar(value="Record")
        self.events_var = tk.StringVar(value="Events: 0")
        self.status_var = tk.StringVar(value="Status: Idle")
        self.file_var = tk.StringVar(value="File: (none)")

        self._current_events: list[dict] = []
        self._current_path: Path | None = None
        self._is_recording = False

        self._build()
        self._refresh_status()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(100, self._poll)

    def _build(self) -> None:
        ttk.Label(self.root, text="Macro Name:").grid(
            row=0, column=0, sticky="w", padx=12, pady=6
        )
        ttk.Entry(self.root, textvariable=self.name_var, width=24).grid(
            row=0, column=1, columnspan=3, sticky="w", padx=12, pady=6
        )

        ttk.Separator(self.root, orient="horizontal").grid(
            row=1, column=0, columnspan=4, sticky="ew", padx=12, pady=4
        )

        self._record_btn = ttk.Button(
            self.root, textvariable=self.record_btn_var, command=self._on_record
        )
        self._record_btn.grid(row=2, column=0, columnspan=2, sticky="w", padx=12, pady=4)
        ttk.Label(self.root, textvariable=self.events_var, foreground="#555").grid(
            row=2, column=2, columnspan=2, sticky="w", padx=12, pady=4
        )

        ttk.Separator(self.root, orient="horizontal").grid(
            row=3, column=0, columnspan=4, sticky="ew", padx=12, pady=4
        )

        ttk.Label(self.root, text="Loop:").grid(row=4, column=0, sticky="e", padx=4, pady=4)
        self._loop_entry = ttk.Entry(self.root, textvariable=self.loop_var, width=5)
        self._loop_entry.grid(row=4, column=1, sticky="w", padx=4, pady=4)
        ttk.Label(self.root, text="Speed:").grid(row=4, column=2, sticky="e", padx=4, pady=4)
        ttk.Entry(self.root, textvariable=self.speed_var, width=5).grid(
            row=4, column=3, sticky="w", padx=4, pady=4
        )

        ttk.Checkbutton(
            self.root,
            text="Loop forever (until F11 / Stop)",
            variable=self.loop_forever_var,
            command=self._on_loop_forever_change,
        ).grid(row=5, column=0, columnspan=4, sticky="w", padx=12, pady=2)

        self._play_btn = ttk.Button(self.root, text="Play", command=self._on_play)
        self._play_btn.grid(row=6, column=0, columnspan=2, padx=12, pady=4)
        self._stop_btn = ttk.Button(self.root, text="Stop", command=self._on_stop)
        self._stop_btn.grid(row=6, column=2, columnspan=2, padx=12, pady=4)

        ttk.Separator(self.root, orient="horizontal").grid(
            row=7, column=0, columnspan=4, sticky="ew", padx=12, pady=4
        )

        self._open_btn = ttk.Button(self.root, text="Open…", command=self._on_open)
        self._open_btn.grid(row=8, column=0, padx=4, pady=4)
        self._save_btn = ttk.Button(self.root, text="Save", command=self._on_save)
        self._save_btn.grid(row=8, column=1, padx=4, pady=4)
        self._save_as_btn = ttk.Button(
            self.root, text="Save As…", command=self._on_save_as
        )
        self._save_as_btn.grid(row=8, column=2, columnspan=2, padx=4, pady=4)

        ttk.Separator(self.root, orient="horizontal").grid(
            row=9, column=0, columnspan=4, sticky="ew", padx=12, pady=4
        )

        ttk.Label(self.root, textvariable=self.status_var).grid(
            row=10, column=0, columnspan=4, sticky="w", padx=12, pady=2
        )
        ttk.Label(self.root, textvariable=self.file_var, foreground="#555").grid(
            row=11, column=0, columnspan=4, sticky="w", padx=12, pady=2
        )

        ttk.Separator(self.root, orient="horizontal").grid(
            row=12, column=0, columnspan=4, sticky="ew", padx=12, pady=4
        )
        ttk.Label(
            self.root,
            text="Hotkeys:  F9 Record  ·  F10 Play  ·  F11 Stop",
            foreground="#555",
        ).grid(row=13, column=0, columnspan=4, padx=12, pady=4)

        if not self.recorder.keyboard_enabled:
            ttk.Label(
                self.root,
                text="Keyboard recording disabled (macOS pynput limitation)",
                foreground="#a06000",
            ).grid(row=14, column=0, columnspan=4, padx=12, pady=2)

    def _loop_count(self) -> int:
        try:
            return max(1, int(self.loop_var.get()))
        except ValueError:
            return 1

    def _speed(self) -> float:
        try:
            return max(0.01, float(self.speed_var.get()))
        except ValueError:
            return 1.0

    def _poll(self) -> None:
        self._refresh_status()
        self.root.after(100, self._poll)

    def _refresh_status(self) -> None:
        if self._is_recording:
            self.events_var.set(f"Events: {len(self.recorder.events())}")
            self.status_var.set("Status: Recording…")
        elif self.player.is_playing():
            self.events_var.set(f"Events: {len(self._current_events)}")
            if self.player.is_infinite:
                self.status_var.set(
                    f"Status: Playing… (loop {self.player.current_loop} / ∞)"
                )
            else:
                total = self.player.total_loops
                if total > 1:
                    self.status_var.set(
                        f"Status: Playing… (loop {self.player.current_loop}/{total})"
                    )
                else:
                    self.status_var.set("Status: Playing…")
        else:
            self.events_var.set(f"Events: {len(self._current_events)}")
            self.status_var.set("Status: Idle")
        self._refresh_buttons()

    def _refresh_buttons(self) -> None:
        recording = self._is_recording
        playing = self.player.is_playing()
        idle = not recording and not playing
        has_events = bool(self._current_events)

        self._record_btn["state"] = "normal" if (idle or recording) else "disabled"
        self._play_btn["state"] = "normal" if (idle and has_events) else "disabled"
        self._stop_btn["state"] = "normal" if playing else "disabled"
        self._open_btn["state"] = "normal" if idle else "disabled"
        self._save_btn["state"] = "normal" if (idle and has_events) else "disabled"
        self._save_as_btn["state"] = "normal" if (idle and has_events) else "disabled"

    def _on_record(self) -> None:
        if self._is_recording:
            self.recorder.stop()
            self._is_recording = False
            self._current_events = _trim_ui_clicks(self.recorder.events())
            self._current_path = None
            self.file_var.set(
                f"File: (unsaved recording — {len(self._current_events)} events)"
            )
            self.record_btn_var.set("Record")
        else:
            self.recorder.start()
            self._is_recording = True
            self.record_btn_var.set("Stop Recording")
        self._refresh_status()

    def _on_play(self) -> None:
        if self._is_recording or not self._current_events:
            return
        self.player.play(
            self._current_events,
            loop=self._loop_count(),
            speed=self._speed(),
            infinite=self.loop_forever_var.get(),
        )
        self._refresh_status()

    def _on_loop_forever_change(self) -> None:
        self._loop_entry["state"] = (
            "disabled" if self.loop_forever_var.get() else "normal"
        )

    def _on_panic_stop(self) -> None:
        if self._is_recording:
            self._on_record()
        elif self.player.is_playing():
            self._on_stop()

    def _on_stop(self) -> None:
        self.player.stop()
        self._refresh_status()

    def _on_open(self) -> None:
        path = filedialog.askopenfilename(
            title="Open Macro",
            filetypes=[("Macro JSON", "*.json"), ("All files", "*")],
        )
        if not path:
            return
        try:
            data = load(path)
        except Exception as exc:
            messagebox.showerror("Open failed", str(exc))
            return
        self._current_events = data.get("events", [])
        self._current_path = Path(path)
        self.name_var.set(data.get("name", self._current_path.stem))
        self.file_var.set(f"File: {self._current_path.name}")
        self._refresh_status()

    def _on_save(self) -> None:
        if self._current_path is None:
            self._on_save_as()
            return
        try:
            save(self._current_events, self._current_path, name=self.name_var.get())
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))
            return
        self.file_var.set(f"File: {self._current_path.name} (saved)")

    def _on_save_as(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Save Macro As",
            defaultextension=".json",
            filetypes=[("Macro JSON", "*.json")],
            initialfile=self.name_var.get(),
        )
        if not path:
            return
        self._current_path = Path(path)
        try:
            save(self._current_events, self._current_path, name=self.name_var.get())
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))
            return
        self.file_var.set(f"File: {self._current_path.name} (saved)")

    def _on_close(self) -> None:
        if self._is_recording:
            self.recorder.stop()
        self.player.stop()
        self.root.destroy()

    def safe_record(self) -> None:
        self.root.after(0, self._on_record)

    def safe_play(self) -> None:
        self.root.after(0, self._on_play)

    def safe_stop(self) -> None:
        self.root.after(0, self._on_panic_stop)

    def run(self) -> None:
        self.root.mainloop()
