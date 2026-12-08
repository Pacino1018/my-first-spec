# Data Model: Task Priorities

## Task

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Existing positive, globally unique, never-reused identifier; unchanged |
| `description` | string | Existing trimmed, non-empty description; unchanged |
| `status` | `open` or `completed` | Existing completion state; unchanged |
| `priority` | `high`, `medium`, or `low` | Required effective value; defaults to `medium`; normalized to lowercase |
| `created_at` | ISO 8601 string | Existing UTC creation timestamp; unchanged |
| `completed_at` | ISO 8601 string or null | Existing completion timestamp; unchanged |

## Task History

| Field | Type | Rules |
|---|---|---|
| `version` | integer | Remains `1`; no format migration or version increment is required |
| `next_id` | integer | Existing never-used next positive integer; unchanged by priority operations |
| `tasks` | array | Existing task records gain an additive `priority` field |

## Priority Normalization

- Accepted CLI values: `high`, `medium`, `low`, case-insensitively.
- Stored values must be one of exactly `high`, `medium`, or `low`.
- Missing stored `priority` is interpreted as `medium` for backward compatibility.
- An existing, malformed `priority` value rejects the task history.
- Duplicate descriptions remain separate tasks with separate IDs.

## State and Views

- Adding a task does not change `next_id` until a valid description and priority are accepted.
- Completing a task preserves its priority and changes only status and `completed_at`.
- Default `open_tasks()` retains ID or storage order.
- Priority sorting filters open tasks first, then orders high, medium, low.
- Tasks sharing a priority remain in ascending ID order.
- No state transition deletes tasks or converts completed tasks back to open.

## JSON Compatibility

Newly saved records:

```json
{
  "id": 1,
  "description": "Write release notes",
  "status": "open",
  "priority": "high",
  "created_at": "2026-12-03T00:00:00+00:00",
  "completed_at": null
}
```

An existing record without `priority` loads with effective `priority: "medium"` and remains valid for subsequent save operations.

## Implementation in `models.py`

- Define `TaskPriority = Literal["high", "medium", "low"]` for static typing.
- Define `normalize_priority(value: str) -> TaskPriority` to trim and lowercase CLI/input values and reject anything outside the three allowed values.
- Extend `Task` with `priority: TaskPriority`.
- `Task.create(task_id, description, priority="medium")` validates and stores the normalized priority. Priority is not used in ID allocation.
- `Task.to_dict()` includes `"priority": self.priority`; the JSON type is a plain lowercase string.
- `Task.from_dict()`:
  - Reads `data.get("priority")`.
  - If the key is absent, assigns `medium`.
  - If present, requires a string and one of `high`, `medium`, `low`.
  - Does not accept case variants from storage; stored JSON should already be normalized. Case-insensitive normalization belongs to CLI/user-input handling, while malformed stored values fail validation.
- `Task.complete()` uses `replace()` to preserve priority while changing only status and `completed_at`.
- `TaskHistory.add(description, priority="medium")` validates before appending and before incrementing `next_id`.

## Malformed Stored Priority Rule (FR-007)

- A present priority that is not a string or is not in `{"high", "medium", "low"}` raises `ValueError("invalid task priority")` in `Task.from_dict()`.
- The current task and the rest of the history are not partially loaded or returned; `TaskHistory.from_dict()` fails the whole load.
- `storage.load_history()` propagates or converts the validation failure to a concise invalid-history error.
- The CLI prints the storage error to stderr and exits non-zero; no task is skipped and no JSON rewrite occurs.
