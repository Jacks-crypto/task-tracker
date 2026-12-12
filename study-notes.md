# Study notes: questions, my answers, correct answers

Questions asked while building this project. "My answer" is what I said at the time.
Re-read these before interviews: they are the kind of "explain why" questions interviewers ask.

---

## Stage 0: Git

### Q1. What does `git remote add origin <url>` do?
**My answer:** (asked this myself)

**Correct answer:** It saves the GitHub address under a nickname, `origin`, like saving a
phone number under a contact name. It uploads nothing. After it, `git push origin main`
means "send my main branch to the address saved as origin". `origin` is only a convention:
any name works. See saved remotes with `git remote -v`.

### Q2. Why should you only use `git commit --amend` before pushing?
**My answer:** (not asked directly)

**Correct answer:** Amending creates a **new** commit with a new hash and throws the old one
away. If the old one was already pushed, GitHub and anyone who pulled it still have it, so
the histories no longer match and you need a force-push, which can wipe other people's work.
Only rewrite history that nobody else has. (We force-pushed once to fix the commit email;
that was okay only because this is a solo repo.)

### Q3. Why did `git merge` give a straight line instead of a fork?
**Correct answer:** `main` had no new commits while I was on the branch, so Git just moved
`main` forward to the branch's commit. This is a **fast-forward** merge. A merge commit
(fork shape) only appears when both branches have new commits.

### Q4. Common mistakes I made
- `git log --oneline -- graph` printed nothing: `--` means "what follows are file names",
  so Git searched for a file called `graph`. The flag is `--graph` (no space).
- `nothing added to commit`: I skipped `git add`. Flow is **edit → add → commit**.
- Committed on `main` by accident: check `git branch` (the `*` line) **before** editing.
- `git branch -c x` creates a branch but does not switch to it. Use `git switch -c x`
  to create and switch, `git switch x` to switch to an existing one.

---

## Stage 1: CLI task manager (`tasks.py`)

### Q5. Why is `new_id = len(tasks) + 1` a bad way to pick IDs?
**My answer:** (not answered)

**Correct answer:** It creates duplicates after a delete.
`add A, add B, add C` gives ids 1, 2, 3. `delete 1` leaves 2 tasks, so the next add gets
`len + 1 = 3`, and now **two tasks have id 3**.

### Q6. Why does every command call `load_data()` again instead of keeping tasks in a global variable?
**My answer:** (not answered)

**Correct answer:** Each `python tasks.py ...` is a **separate run** of the program. When it
finishes, everything in memory is gone. The file is the only thing that survives between
runs, so every command must read it fresh: **load → change → save**.

### Q7. Is it a bug that `max(id) + 1` reuses an ID after the highest task is deleted?
**My answer:** Not really sure.

**Correct answer:** Yes. An ID should mean "this exact thing, forever". If task 3 is deleted
and a new task gets id 3, anything that still points at 3 (comments, links, logs) now silently
points at the wrong task. Fix: store a `next_id` counter that only ever goes up. Databases do
the same thing with auto-increment IDs, which are never reused.

### Q8. Why does `delete_task` not decrease `next_id`?
**My answer:** It doesn't decrease next id to prevent the reusing of the ids, with the
counter always going up. ✅

**Correct answer:** Correct. If it went down, the next `add` would hand out an ID that was
already used, which is exactly the bug from Q7.

### Q9. What is the `isinstance(data, list)` block in `load_data` for?
**Correct answer:** The old file format was a plain list; the new one is
`{"next_id": ..., "tasks": [...]}`. This block upgrades old files when they are loaded so
existing data doesn't break. Changing stored data to a new layout is called a **migration**.

### Q10. If `tasks.json` is corrupted, why exit with an error instead of just starting with an empty list?
**Correct answer:** Starting empty would **destroy data**: the next `add` would save
`[new task]` over the broken file and every old task would be gone for good. Rule: when data
looks wrong, **stop, don't guess**. Refusing to run is annoying; losing data is far worse.
`sys.exit("message")` also returns exit code 1 (failure), which scripts and CI rely on.

### Q11. Bug hunt: which bad inputs does `tasks.py` still not handle?
Tested by writing each value into `tasks.json` and running a command:

| Content of tasks.json | Result |
|---|---|
| empty file | ✅ friendly "corrupted" message |
| `[{"id": 1, "title": "x",` | ✅ friendly "corrupted" message |
| `[]` | ✅ "No tasks yet" |
| `{}` | 💥 `KeyError: 'tasks'` |
| `{"tasks": []}` then `add` | 💥 `KeyError: 'next_id'` |
| `"hello"` | 💥 `TypeError` |
| a task with no `"done"` field | 💥 `KeyError: 'done'` |
| `next_id` is 1 but task 1 exists, then `add` | 🤫 **silent bug**: two tasks with id 1 |
| title with emoji (`☕`) | 💥 `UnicodeEncodeError` on some Windows terminals |

**Lesson:** Piece 3 only catches text that **isn't valid JSON**. These are valid JSON with
the **wrong shape**, which is a different problem: checking the structure of data is called
**validation**. In Stage 3 a library (Pydantic) does this for us. The silent bug is the most
dangerous kind because nothing tells you it happened.

### Q12. ✅ Stage 1 check: why use a database instead of a JSON file?
**My answer:** A database is better since the higher the number goes, there are too many
dictionaries for each id.

**Feedback:** Partly right: it is about scale. But the real cause is how the file is used.

**Correct answer:**
1. **Speed at scale.** Every command reads the *entire* file and rewrites the *entire* file,
   even to change one task. With 1 million tasks, marking one done rewrites 1 million. A
   database changes only the row you touched, and uses **indexes** to find it without
   scanning everything.
2. **Two users at once.** If two people run `add` at the same time, both load the same
   list, both add a task, and the second save overwrites the first: a task is **lost**
   (a "lost update" / race condition). Databases handle many users safely with locking and
   **transactions**.
3. **Searching.** "Unfinished tasks created this week" means loading everything into Python
   and looping. In SQL it is one query:
   `SELECT * FROM tasks WHERE done = false AND created_at > '2026-12-07';`
4. **Crash safety.** If the computer dies halfway through writing the file, the file is
   half-written and broken. A database transaction either fully happens or doesn't happen
   at all.
5. **Rules about the data.** Nothing stops a task missing its `done` field (see Q11).
   A database enforces a **schema**: required columns, types, unique IDs, and links
   between tables (a comment must belong to a task that exists).

These are exactly the topics of Stage 2.
