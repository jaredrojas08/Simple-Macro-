import argparse
import time

from macro_io import load, save
from player import MacroPlayer
from recorder import MacroRecorder


def cmd_record(args: argparse.Namespace) -> None:
    print(f"Recording to {args.output}.")
    print("Press Ctrl+C in this terminal to stop.")
    recorder = MacroRecorder()
    recorder.start()
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    finally:
        recorder.stop()
    events = recorder.events()
    save(events, args.output, name=args.name or "")
    print(f"Saved {len(events)} events to {args.output}.")


def cmd_play(args: argparse.Namespace) -> None:
    data = load(args.input)
    events = data["events"]
    print(
        f"Playing {len(events)} events from {args.input} "
        f"(loop={args.loop}, speed={args.speed}x)."
    )
    print("Press Ctrl+C to stop early.")
    player = MacroPlayer()
    player.play(events, loop=args.loop, speed=args.speed)
    try:
        player.wait()
    except KeyboardInterrupt:
        player.stop()
        player.wait()
    print("Done.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="macro")
    sub = parser.add_subparsers(dest="command", required=True)

    rec = sub.add_parser("record", help="Record a new macro and save it to a JSON file")
    rec.add_argument("output", help="Output JSON path")
    rec.add_argument("--name", default=None, help="Optional macro name")
    rec.set_defaults(func=cmd_record)

    pl = sub.add_parser("play", help="Play back a macro from a JSON file")
    pl.add_argument("input", help="Input JSON path")
    pl.add_argument("--loop", type=int, default=1, help="Number of times to loop")
    pl.add_argument(
        "--speed", type=float, default=1.0, help="Playback speed multiplier"
    )
    pl.set_defaults(func=cmd_play)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
