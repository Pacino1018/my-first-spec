# Data Model: CLI Todo List

## Task

| Field | Type | Rules |
|-------|------|-------|
| `id` | integer | Required; positive; globally unique and never reused |
| `description` | string | Required; trimmed; cannot be empty |
| `status` | string | Required; one of `open` or `completed` |
| `created_at` | ISO 8601 string | Required; UTC timestamp |
| `completed_at` | ISO 8601 string or null | Required; null for open tasks, timestamp for completed tasks |

## Task History

| Field | Type | Rules |
|-------|------|-------|
| `version` | integer | Required; initial value is 1 |
| `next_id` | integer | Required; next never-used positive integer |
| `tasks` | array of Task | Required; may contain open and completed tasks |

## State Transition

1. A task starts in `open` status.
2. Marking an open task completed changes `status` to `completed`.
3. `completed_at` is set once to an ISO 8601 UTC timestamp.
4. Completed tasks are not modified, deleted, or converted back to open tasks.
5. Invalid identifiers do not change the task history.

## Validation Rules

- Reject descriptions that contain no characters after trimming.
- Preserve duplicate descriptions as distinct tasks with distinct IDs.
- Refuse to complete a task that does not exist or is already completed.
- Reject malformed JSON, unexpected root types, invalid status values, and invalid task records.
- Do not overwrite stored data unless a complete, validated in-memory update is ready.
