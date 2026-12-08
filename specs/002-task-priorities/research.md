# Phase 0 Research: Task Priorities

## Decision: Add a Plain String Priority Field

**Decision:** Represent priority as a typed string field (`TaskPriority = Literal["high", "medium", "low"]`) and store it as the JSON key `priority`.

**Rationale:** A plain string is stable, human-readable, and backward-compatible with the existing JSON format. Python `Literal` provides static type guidance without adding a serialization dependency or changing the persisted shape into objects.

**Alternatives considered:**
- Python `Enum`: rejected for this small CLI because JSON serialization and legacy-record handling become more complex than a validated string.
- Separate priority file or mapping: rejected because it risks synchronization and conflicts with one-file JSON persistence.
- Replacing the history format or raising the history version: unnecessary for an additive optional field.

## Decision: Legacy Priority Default

**Decision:** When `priority` is absent in a stored task, load it as `medium`. If `priority` exists, it must be a lowercase or case-insensitively normalized string in the allowed set.

**Rationale:** The existing data model has no priority field. Reading missing fields as medium preserves existing tasks without rewriting or deleting them. Malformed values remain validation errors, so bad storage is not silently accepted.

## Decision: CLI Priority Arguments

**Decision:** Use `--priority` (or `-p`) on `add` and `list`.
- `python -m todo add "Task" --priority high`
- `python -m todo list --priority high` filters open tasks.
- `python -m todo list --sort-priority` sorts open tasks high to low.
- `--priority` and `--sort-priority` may be combined; filtering happens first, then priority sorting.

**Rationale:** A normal optional flag preserves existing command calls and makes filtering and sorting explicitly requested. Separate boolean sorting avoids ambiguity for the default list order.

**Alternatives considered:**
- Positional priority values: rejected because they reduce backward compatibility and ambiguity for descriptions.
- Sorting by default: rejected because existing `list` behavior should remain stable unless the user opts into priority sorting.
- A combined `--sort` flag with a value: this is more flexible but less direct for the two requested behaviors.

## Decision: Display Format

**Decision:** Preserve the existing `ID  DESCRIPTION` format in default and sorted/filtered list output, and add priority as `ID  PRIORITY  DESCRIPTION` only when priority-specific behavior is requested.

**Rationale:** The base format remains backward-compatible, while priority-aware views should make the priority visible. Tests and documentation will establish the exact output contract.

## Decision: Malformed Stored Priority Handling (FR-007)

**Decision:** Treat malformed stored priority values as invalid history and fail the complete load operation. Do not skip a task, silently substitute a different priority, rewrite the file, or allow partial data to enter the CLI.

**Rationale:** Skipping a task is destructive and violates the project's completed-task-preservation constraints. Silent substitution could change behavior and hide corrupted data. Whole-load failure preserves every stored record unchanged and lets the CLI report a clear storage-validation error.

**Implementation location:**
- `Task.from_dict()` validates the presence and type of `priority`.
- A missing key is the only backward-compatibility exception and becomes `medium`.
- A present non-string or value outside `high`, `medium`, `low` raises `ValueError("invalid task priority")`.
- `TaskHistory.from_dict()` propagates that validation failure while it parses the task list.
- `storage.load_history()` converts model validation failures into a concise invalid-history error and the CLI prints it to stderr and exits non-zero.
- `save_history()` is never called after a load failure, so malformed data is not overwritten.

**Error behavior:**
- Direct model/load callers receive `ValueError` for a malformed priority.
- CLI commands receive `Error: stored task history is invalid` or a similarly concise storage-validation message and stop before outputting task views or mutating `next_id`.

## Resolved Unknowns

- Storage representation: additive `priority` string field.
- Legacy records: missing field means medium; malformed field is invalid.
- CLI syntax: `add --priority/-p`, `list --priority/-p`, `list --sort-priority`.
- Same-priority order: stable ascending task ID order.
- Sorting scope: unfinished tasks only.
