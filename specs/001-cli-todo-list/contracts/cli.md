# CLI Contract

## Add a Task

```text
python -m todo add "Write release notes"
```

**Success**: Creates an open task and prints `Added task 1: Write release notes`.

**Failure**:
- Empty description: prints `Error: task description cannot be empty` to stderr and exits non-zero.
- Storage unavailable: prints a concise storage error to stderr and exits non-zero.

## List Unfinished Tasks

```text
python -m todo list
```

**Success**: Prints one line per open task using `ID  DESCRIPTION` format.

**Empty result**: Prints `No unfinished tasks.`

## Complete a Task

```text
python -m todo done 1
```

**Success**: Marks task 1 completed and prints `Completed task 1: Write release notes`.

**Failure**:
- Unknown or already completed ID: prints `Error: unfinished task 1 was not found` to stderr.
- Invalid ID: prints `Error: task ID must be a positive integer` to stderr.

## Review Completed Tasks

```text
python -m todo completed
```

**Success**: Prints one line per completed task using `ID  DESCRIPTION  COMPLETED_AT` format.

**Empty result**: Prints `No completed tasks.`

## General Behavior

- Commands are entered directly in the terminal.
- Normal output uses stdout.
- User and storage errors use stderr.
- Invalid commands display concise usage help and exit non-zero.
- The normal workflow exposes no delete operation.
