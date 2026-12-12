import argparse
import json
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).parent / "tasks.json"


# ---------- storage: the only part that knows about the file ----------

def load_tasks() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def save_tasks(tasks: list[dict]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


# ---------- commands ----------

def add_task(title: str) -> None:
    tasks = load_tasks()
    new_id = max((t["id"] for t in tasks), default=0) + 1
    task = {
        "id": new_id,
        "title": title,
        "done": False,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Added task {new_id}: {title}")


def list_tasks() -> None:
    tasks = load_tasks()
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
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"No task with id {task_id}. Run 'python tasks.py list' to see your tasks.")
        return
    task["done"] = True
    save_tasks(tasks)
    print(f"Marked task {task_id} as done")


def delete_task(task_id: int) -> None:
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"No task with id {task_id}. Run 'python tasks.py list' to see your tasks.")
        return
    tasks.remove(task)
    save_tasks(tasks)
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