#!/usr/bin/env python3
"""
prompt_logger.py — logs prompt text + timestamp to YYYY_MM_DD__PROMPT_HISTORY.md
Reads prompt from USER_PROMPT env var (set by Kiro runCommand hooks).
"""
import sys
import os
from datetime import datetime

# Target dir for session files (flat, no date subfolders)
SESSION_DIR = os.path.join(os.path.dirname(__file__), "temp")

def get_history_path():
    date_str = datetime.now().strftime("%Y_%m_%d")
    return os.path.join(SESSION_DIR, f"{date_str}__PROMPT_HISTORY.md")

def main():
    # Primary: USER_PROMPT env var (set by Kiro runCommand)
    prompt = os.environ.get('USER_PROMPT', '').strip()

    # Fallback: argv or stdin
    if not prompt:
        if len(sys.argv) > 1:
            prompt = " ".join(sys.argv[1:]).strip()
        else:
            prompt = sys.stdin.read().strip()

    if not prompt:
        print("prompt_logger: empty prompt, skipping", file=sys.stderr)
        sys.exit(0)

    os.makedirs(SESSION_DIR, exist_ok=True)
    path = get_history_path()

    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Prompt History\n")

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = f"\n---------------\n## [{ts}]\n{prompt}\n"

    with open(path, "a", encoding="utf-8") as f:
        f.write(entry)

    print(f"prompt_logger: logged to {path} at {ts}")

if __name__ == "__main__":
    main()
