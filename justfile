# Macro recorder / player — common commands
# Run `just` (no args) to see this list.

venv := ".venv"
python := venv / "bin/python"
pip := venv / "bin/pip"

# Show available recipes
default:
    @just --list

# First-time setup: create venv and install dependencies
setup:
    python3 -m venv {{venv}}
    {{pip}} install --upgrade pip
    {{pip}} install -r requirements.txt
    @echo ""
    @echo "Setup complete."
    @echo "Record:  just record my_macro.json"
    @echo "Play:    just play my_macro.json"
    @echo "macOS users: grant Accessibility permission to your terminal"
    @echo "             (System Settings → Privacy & Security → Accessibility)"

# Launch the GUI
run:
    {{python}} main.py

# Record a macro to a file from the CLI (Ctrl+C in the terminal to stop)
record output="macro.json":
    {{python}} cli.py record {{output}}

# Play a macro file back
play input="macro.json" loop="1" speed="1.0":
    {{python}} cli.py play {{input}} --loop {{loop}} --speed {{speed}}

# Remove venv and Python caches
clean:
    rm -rf {{venv}}
    find . -type d -name __pycache__ -exec rm -rf {} +
    @echo "Cleaned. Run 'just setup' to reinstall."

# Reinstall from scratch
reset: clean setup

# Lock current dependency versions
freeze:
    {{pip}} freeze > requirements.lock.txt
