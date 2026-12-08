# Quickstart: Task Priorities

## Prerequisites

- Python 3.11 or newer
- Standard-library-only project dependencies
- Writable per-user application-data directory
- Run commands from the repository root

## Validate Priority Input

```text
python -m todo add "Resolve incident" --priority high
python -m todo add "Review pull request"
python -m todo add "Clean notes" --priority low
```

Expected:
- The first task gets high priority.
- The second task gets the medium default.
- The third task gets low priority.
- IDs remain monotonic and duplicate descriptions remain separate.

## Sort Unfinished Tasks

```text
python -m todo list --sort-priority
```

Expected: open tasks appear high, medium, low. Equal-priority tasks are ordered by ascending ID.

## Filter Unfinished Tasks

```text
python -m todo list --priority high
python -m todo list -p medium
python -m todo list --priority low
```

Expected: only open tasks matching the requested priority are shown.

## Combine Filter and Sort

```text
python -m todo list --priority medium --sort-priority
```

Expected: the medium subset is returned; sorting has no visible effect within a single-priority subset.

## Preserve Priority Through Completion

```text
python -m todo done 1
python -m todo completed
```

Expected: task 1 retains high priority and remains visible in completed history.

## Validate Legacy Records

Create or load an existing task record without a `priority` field.

Expected:
- The record loads as medium priority.
- Its ID and completion state remain unchanged.
- It remains available to list, done, and completed workflows.

## Validate Malformed Priority Records

Load a history containing a present `priority` value such as `urgent`, `null`, or a number.

Expected:
- The entire load fails; no task is skipped or partially returned.
- The CLI reports `Error: stored task history is invalid` to stderr and exits non-zero.
- The JSON file is not rewritten.

## Automated Test Command

```text
python -m unittest discover -s tests -p "test_*.py"
```

The suite should cover priority defaults, normalization, invalid values, sorting, filtering, legacy records, persistence, completion, and absence of deletion behavior.
