from hotkeys import HotkeyManager
from player import MacroPlayer
from recorder import MacroRecorder
from ui import MacroUI

HOTKEY_RECORD = "<f9>"
HOTKEY_PLAY = "<f10>"
HOTKEY_STOP = "<f11>"


def main() -> None:
    recorder = MacroRecorder(
        ignore_keys={HOTKEY_RECORD, HOTKEY_PLAY, HOTKEY_STOP}
    )
    player = MacroPlayer()
    ui = MacroUI(recorder, player)

    hotkeys = HotkeyManager(
        {
            HOTKEY_RECORD: ui.safe_record,
            HOTKEY_PLAY: ui.safe_play,
            HOTKEY_STOP: ui.safe_stop,
        }
    )
    hotkeys.start()

    try:
        ui.run()
    finally:
        hotkeys.stop()
        recorder.stop()
        player.stop()


if __name__ == "__main__":
    main()
