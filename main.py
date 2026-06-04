from player import MacroPlayer
from recorder import MacroRecorder
from ui import MacroUI


def main() -> None:
    recorder = MacroRecorder()
    player = MacroPlayer()
    ui = MacroUI(recorder, player)
    try:
        ui.run()
    finally:
        recorder.stop()
        player.stop()


if __name__ == "__main__":
    main()
