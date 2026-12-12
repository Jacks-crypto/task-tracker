import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).parent / "tasks.json"


# ---------- storage: the only part that knows about the file ----------

def load_data() -> dict:
    """Return {"next_id": int, "tasks": [...]}"""
    if not DATA_FILE.exists():
        return {"next_id": 1, "tasks": []}
    try:
        with DATA_FILE.open(encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        sys.exit(
            f"Error: {DATA_FILE.name} is corrupted (line {e.lineno}, column {e.colno}).\n"
            f"Fix it by hand, or rename it to start fresh. Your tasks were NOT changed."
        )
    if isinstance(data, list):
        # Old format was just a list of tasks: upgrade it
        next_id = max((t["id"] for t in data), default=0) + 1
        data = {"next_id": next_id, "tasks": data}
    return data


def save_data(data: dict) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ---------- commands ----------

def add_task(title: str) -> None:
    data = load_data()
    new_id = data["next_id"]
    data["next_id"] += 1  # only ever goes up, so ids are never reused
    data["tasks"].append({
        "id": new_id,
        "title": title,
        "done": False,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    })
    save_data(data)
    print(f"Added task {new_id}: {title}")


def list_tasks() -> None:
    tasks = load_data()["tasks"]
    if not tasks:
        print("No tasks yet. Add one with: python tasks.py add \"Something to do\"")
        return
    for t in tasks:
        mark = "x" if t["done"] else " "
        print(f"[{mark}] {t['id']:<3} {t['title']}")


def find_task(tasks: list[dict], task_id: int) -> dict | None:
    for t in tasks:
        if t["id"] == task_id:
            return t
    return None


def mark_done(task_id: int) -> None:
    data = load_data()
    task = find_task(data["tasks"], task_id)
    if task is None:
        print(f"No task with id {task_id}. Run 'python tasks.py list' to see your tasks.")
        return
    task["done"] = True
    save_data(data)
    print(f"Marked task {task_id} as done")


def delete_task(task_id: int) -> None:
    data = load_data()
    task = find_task(data["tasks"], task_id)
    if task is None:
        print(f"No task with id {task_id}. Run 'python tasks.py list' to see your tasks.")
        return
    data["tasks"].remove(task)
    save_data(data)
    print(f"Deleted task {task_id}: {task['title']}")


# ---------- command-line parsing ----------

def main() -> None:
    parser = argparse.ArgumentParser(description="A simple task manager")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a task")
    add_p.add_argument("title")

    sub.add_parser("list", help="List tasks")

    done_p = sub.add_parser("done", help="Mark a task as done")
    done_p.add_argument("id", type=int)

    delete_p = sub.add_parser("delete", help="Delete a task")
    delete_p.add_argument("id", type=int)

    args = parser.parse_args()

    if args.command == "add":
        add_task(args.title)
    elif args.command == "list":
        list_tasks()
    elif args.command == "done":
        mark_done(args.id)
    elif args.command == "delete":
        delete_task(args.id)


if __name__ == "__main__":
    main()