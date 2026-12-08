# CLI Contract: Task Priorities

## Add with Priority

```text
python -m todo add "Write release notes" --priority high
python -m todo add "Review pull request" -p low
python -m todo add "Update documentation"
```

**Success:** Creates an open task with the normalized priority and prints:

```text
Added task 1: Write release notes [high]
```

If `--priority` is omitted, the effective priority is `medium`.

**Failure:**
- Unsupported priority: `Error: priority must be one of high, medium, low`, stderr, non-zero.
- Empty description or storage errors retain the existing concise errors.
- Invalid input does not consume or advance `next_id`.

## List by Priority

```text
python -m todo list --priority high
python -m todo list -p low
python -m todo list --sort-priority
python -m todo list --priority medium --sort-priority
```

Priority-aware output uses:

```text
ID  PRIORITY  DESCRIPTION
```

Examples:

```text
1  high  Write release notes
3  medium  Update documentation
```

**Filtering:** `--priority`/`-p` includes only unfinished tasks with that exact normalized priority.

**Sorting:** `--sort-priority` orders unfinished tasks high, medium, low. Equal-priority tasks remain in ascending ID order.

**Combined behavior:** Filter first, then sort remaining results.

**Empty states:**
- Default no-open-task state remains `No unfinished tasks.`
- Priority-filtered state with no matches prints `No unfinished tasks with priority high.`

## Invalid Priority

```text
python -m todo add "Task" --priority urgent
python -m todo list --priority urgent
```

Print to stderr: `Error: priority must be one of high, medium, low` and exit non-zero.

Case-insensitive input such as `HIGH`, `High`, or `medium` is normalized to lowercase.

## Malformed Stored Priority

A missing stored `priority` field is legacy-compatible and loads as `medium`.

A present priority that is not a string or is not one of `high`, `medium`, or `low` causes the complete history load to fail:

- No task is skipped.
- No malformed or valid task is partially returned.
- The stored JSON file is not rewritten.
- The CLI prints `Error: stored task history is invalid` to stderr and exits non-zero.

## Existing Commands

- `done` continues to complete an unfinished task without changing priority.
- `completed` continues to retain and display completed history.
- No `delete`, `remove`, or `clear` command is added.
