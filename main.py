"""
todo.py — A simple command-line to-do list application.
Tasks persist between runs via a local JSON file (todo_data.json).


Supported commands:
    add <task description>   → add a new task
    list                     → show all tasks with status
    done <task_number>       → mark a task as completed
    delete <task_number>     → remove a task
    exit                     → save and quit
"""

import json
import os

# ─────────────────────────────────────────────
#  Configuration
# ─────────────────────────────────────────────

DATA_FILE = "todo_data.json"   # saved in the same folder as this script


# ─────────────────────────────────────────────
#  Persistence helpers
# ─────────────────────────────────────────────

def load_tasks() -> list[dict]:
    """Load tasks from the JSON file. Returns an empty list if file doesn't exist."""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_tasks(tasks: list[dict]) -> None:
    """Save the current task list to the JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)


# ─────────────────────────────────────────────
#  Display helper
# ─────────────────────────────────────────────

def print_tasks(tasks: list[dict]) -> None:
    """Print all tasks with index numbers and completion status."""
    print()
    if not tasks:
        print("  (no tasks yet)")
    else:
        for i, task in enumerate(tasks, start=1):
            status = "✓" if task["done"] else " "
            print(f"  [{status}] {i}. {task['text']}")
    print()


# ─────────────────────────────────────────────
#  Command handlers
# ─────────────────────────────────────────────

def cmd_add(tasks: list[dict], description: str) -> None:
    """Add a new incomplete task."""
    if not description.strip():
        print("  ⚠  Please provide a task description.  e.g.  add Buy milk")
        return
    tasks.append({"text": description.strip(), "done": False})
    print(f'  ✔  Added: "{description.strip()}"')


def cmd_done(tasks: list[dict], raw_number: str) -> None:
    """Mark a task as completed by its 1-based index."""
    index = _parse_index(raw_number, tasks)
    if index is None:
        return
    if tasks[index]["done"]:
        print(f"  ℹ  Task {index + 1} is already marked as done.")
    else:
        tasks[index]["done"] = True
        print(f'  ✔  Marked as done: "{tasks[index]["text"]}"')


def cmd_delete(tasks: list[dict], raw_number: str) -> None:
    """Delete a task by its 1-based index."""
    index = _parse_index(raw_number, tasks)
    if index is None:
        return
    removed = tasks.pop(index)
    print(f'  🗑  Deleted: "{removed["text"]}"')


# ─────────────────────────────────────────────
#  Utility: safe index parsing
# ─────────────────────────────────────────────

def _parse_index(raw: str, tasks: list[dict]) -> int | None:
    """
    Convert a 1-based user-supplied number to a 0-based list index.
    Returns None and prints a friendly error if the number is invalid.
    """
    if not raw.strip():
        print("  ⚠  Please provide a task number.  e.g.  done 2")
        return None
    try:
        number = int(raw.strip())
    except ValueError:
        print(f'  ⚠  "{raw.strip()}" is not a valid number.')
        return None
    if number < 1 or number > len(tasks):
        if tasks:
            print(f"  ⚠  Task {number} doesn't exist. Valid range: 1–{len(tasks)}.")
        else:
            print("  ⚠  There are no tasks yet.")
        return None
    return number - 1   # convert to 0-based index


# ─────────────────────────────────────────────
#  Main REPL loop
# ─────────────────────────────────────────────

def main() -> None:
    tasks = load_tasks()

    print("=" * 44)
    print("       📝  My To-Do List (CLI Edition)")
    print("=" * 44)
    print("  Commands: add · list · done · delete · exit")
    print("=" * 44)
    print_tasks(tasks)

    while True:
        try:
            raw_input = input("› ").strip()
        except (EOFError, KeyboardInterrupt):
            # Handle Ctrl+D / Ctrl+C gracefully
            raw_input = "exit"

        if not raw_input:
            continue

        # Split into command word + remainder
        parts   = raw_input.split(maxsplit=1)
        command = parts[0].lower()
        arg     = parts[1] if len(parts) > 1 else ""

        if command == "add":
            cmd_add(tasks, arg)

        elif command == "list":
            # 'list' has no argument; just fall through to the display below
            pass

        elif command == "done":
            cmd_done(tasks, arg)

        elif command == "delete":
            cmd_delete(tasks, arg)

        elif command == "exit":
            save_tasks(tasks)
            print(f"\n   Tasks saved to {DATA_FILE}. byebye!\n")
            break

        else:
            print(f'  ⚠  Unknown command: "{command}"')
            print("  Valid commands: add · list · done · delete · exit")

        # Always show the updated list after every command
        print_tasks(tasks)

        # Auto-save after every change so data is never lost on a crash
        save_tasks(tasks)


# ─────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────

if __name__ == "__main__":
    main()