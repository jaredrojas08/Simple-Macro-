# Macro Recorder

Record mouse clicks and keyboard input, save to JSON, play them back later. Simple design
until I get better at designing things :)

## Features

- Record discrete events (mouse clicks, key presses, key releases) with
  precise timestamps
- Save / load macros as readable JSON (schema-versioned)
- Loop count and playback speed multiplier
- Global hotkeys (work from any app):
    - `F9` — Record toggle
    - `F10` — Play
    - `F11` — Stop (panic key — aborts recording or playback)
- Live event counter while recording
- Live loop progress while playing (`Playing… (loop 3/5)`)
- CLI for headless record/play workflows

Mouse _movement_ between clicks isn't recorded yet — only click locations.
That's enough for "click these 5 spots in order" style macros but not for
drag gestures or smooth aiming. On the backlog.

**macOS:** keyboard recording is disabled by default. pynput's keyboard
listener calls a Carbon API (`TSMGetInputSourceProperty`) off the main
thread, which macOS 14+ hard-crashes (`dispatch_assert_queue_fail`).
Mouse recording works normally. Global hotkeys (`F9` / `F10` / `F11`)
also work because `GlobalHotKeys` doesn't trigger the same code path.
Re-enable at your own risk with `MacroRecorder(record_keyboard=True)`.

## Requirements

- Python 3.10+
- macOS only: Tk bindings + Accessibility permission (see below)
- [`just`](https://github.com/casey/just) for the convenience commands
  (optional)

### macOS setup

```bash
brew install python-tk@3.14   # match your Python minor version
```

On first launch, macOS will prompt to grant **Accessibility** permission
to your terminal (or whatever Python is being run from). Approve under
**System Settings → Privacy & Security → Accessibility**, then relaunch.
`pynput` needs this for synthetic input _and_ for the global hotkey
listener.

## Quick start

```bash
just setup    # creates .venv and installs pynput
just run      # launches the GUI
```

## GUI usage

1. Click **Record** (or press `F9`). Status flips to "Recording…".
2. Do whatever sequence of clicks and keypresses you want to capture.
3. Press `F9` again (or click **Stop Recording**). The event count
   reflects what was captured.
4. Adjust **Loop** and **Speed** if you want.
5. Press `F10` (or click **Play**) to replay. `F11` aborts.
6. **Save** writes the macro to JSON for later use. **Open** loads one.

## CLI usage

For headless workflows or scripting:

```bash
# Record (Ctrl+C in the terminal to stop)
just record my_macro.json
# or: python cli.py record my_macro.json

# Play
just play my_macro.json
# or: python cli.py play my_macro.json --loop 3 --speed 1.5
```

## Macro file format

JSON, schema-versioned for future-proofing. Example:

```json
{
    "schema_version": 1,
    "name": "my_macro",
    "created_at": "2026-06-04T01:23:45+00:00",
    "events": [
        { "type": "key", "t_ms": 120, "key": "a", "action": "press" },
        { "type": "key", "t_ms": 180, "key": "a", "action": "release" },
        {
            "type": "mouse_click",
            "t_ms": 450,
            "button": "left",
            "x": 800,
            "y": 400,
            "action": "press"
        },
        {
            "type": "mouse_click",
            "t_ms": 510,
            "button": "left",
            "x": 800,
            "y": 400,
            "action": "release"
        }
    ]
}
```

- `t_ms` — milliseconds since the start of the recording
- Keys: single characters (`"a"`, `"A"`, `"1"`) or special keys wrapped
  in angle brackets (`"<shift>"`, `"<space>"`, `"<f9>"`)
- Mouse buttons: `"left"`, `"right"`, `"middle"`

The format is human-readable on purpose so you can edit a macro file by
hand if you need to tweak timings or coordinates.

## Known limitations

- **No mouse movement tracking.** Only click positions are recorded.
  Continuous motion is on the backlog.
- **Coordinates are raw pixels.** Record and play on the same monitor /
  resolution setup; switching DPI between record and replay will misclick.
- **Two pynput listeners run during recording** (the recorder and the
  hotkey listener). Both need macOS Accessibility permission.
- **F9 / F10 / F11 are filtered out of recordings** via the recorder's
  `ignore_keys` set — they will never appear in a macro file even though
  the recorder's listener sees them.

## Planned next

- Continuous mouse motion
- Configurable hotkeys
