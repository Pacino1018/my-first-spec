# Quickstart Validation

## Prerequisites

- Python 3.11 or newer
- A writable per-user application data directory

## Install and Run

No third-party packages are required. From the repository root, run commands through the Python
module entry point.

## Validation Scenarios

### 1. Add a Task

```text
python -m todo add "Review pull request"
```

Expected: The task is confirmed with a stable numeric identifier.

### 2. List Unfinished Tasks

```text
python -m todo list
```

Expected: `Review pull request` appears once as an unfinished task.

### 3. Complete the Task

```text
python -m todo done 1
```

Expected: The task is marked completed and is absent from the unfinished list.

### 4. Review Completed History

```text
python -m todo completed
```

Expected: Task 1 appears with its description and completion timestamp.

### 5. Verify Persistence

Close and reopen the terminal, then run:

```text
python -m todo completed
```

Expected: The completed task remains available.

## Command Summary

```text
python -m todo add "Write release notes"
python -m todo list
python -m todo done 1
python -m todo completed
```

- `add` stores a non-empty task and prints `Added task <id>: <description>`.
- `list` prints open tasks as `ID  DESCRIPTION`; it prints `No unfinished tasks.` when empty.
- `done` completes an open task and prints `Completed task <id>: <description>`.
- `completed` prints `ID  DESCRIPTION  COMPLETED_AT`; it prints `No completed tasks.` when empty.

## Automated Test Command

```text
python -m unittest discover -s tests -p "test_*.py"
```

The test suite should cover adding, listing, completing, reviewing history, duplicate descriptions,
invalid IDs, empty descriptions, persistence, and malformed storage.
