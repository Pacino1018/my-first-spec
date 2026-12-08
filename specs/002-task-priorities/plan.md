# Implementation Plan: Task Priorities

**Branch**: `002-task-priorities` | **Date**: 2026-12-03 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-task-priorities/spec.md`

## Summary

Add task priority support to the existing Python CLI. The implementation will use an additive plain-string `priority` field on `Task`, typed with `Literal["high", "medium", "low"]`, validated at model and CLI boundaries, and persisted in the existing JSON task-history file. Priority options will support explicit add values, default medium behavior, list filtering, and high-to-low sorting while preserving monotonic IDs and completed history.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: Python standard library only

**Storage**: Existing UTF-8 JSON task-history file in the per-user application-data directory

**Testing**: Python `unittest`, temporary directories, direct CLI calls, and subprocess persistence checks

**Target Platform**: Windows, Linux, and macOS terminals

**Project Type**: Single-project command-line application

**Performance Goals**: Priority filtering and sorting complete within normal interactive response time; sorting remains linear for the small personal task-history scale

**Constraints**:
- No third-party runtime dependencies
- Explicit type annotations required
- Existing history format remains version `1`
- Missing legacy priority fields load as `medium`
- Malformed stored priority values are rejected
- No delete, remove, or clear operation

**Scale/Scope**: One local developer and a small personal task history

## Constitution Check

*GATE: Pass before Phase 0 research and re-check after Phase 1 design.*

- Specification precedes implementation: Pass — a complete spec exists.
- Python 3.11+ standard library: Pass — no new dependencies.
- Type annotations: Pass — priority will use `Literal` or a validated alias.
- Test-first development: Pass — tests will be required before model and CLI changes.
- Simple design: Pass — an additive field and list operations avoid new abstractions.
- JSON persistence stability: Pass — existing history version and fields remain unchanged apart from additive `priority`.
- Completed-task preservation: Pass — completion replaces status/timestamp only and retains priority.
- No deletion: Pass — no delete command or storage removal operation is introduced.

## Project Structure

### Documentation (this feature)

```text
specs/002-task-priorities/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── cli.md
└── tasks.md
```

### Source Code (repository root)

```text
src/todo/
├── __init__.py
├── __main__.py
├── cli.py
├── models.py
└── storage.py

tests/
├── test_cli.py
├── test_models.py
└── test_storage.py
```

**Structure Decision**: Reuse the existing package and test layout. `models.py` owns priority validation and sorting/filtering behavior, `cli.py` owns argument parsing and output, and `storage.py` continues to perform UTF-8 JSON load/save of the same history structure.

## Phase 0 Outcome

See [research.md](./research.md). The plan uses a plain JSON string field rather than an `Enum`, with legacy missing values defaulting to medium and malformed values rejected.

## Phase 1 Outcome

See [data-model.md](./data-model.md), [contracts/cli.md](./contracts/cli.md), and [quickstart.md](./quickstart.md).

The implementation approach is:

1. Add `TaskPriority = Literal["high", "medium", "low"]` and `priority: TaskPriority` to `Task`. The JSON representation remains a plain lowercase string, not an object or `Enum` type.
2. Add `normalize_priority()` for case-insensitive CLI input, and exact allowed-value validation in `Task.create()` and `Task.from_dict()`.
3. Treat a missing `priority` key in `Task.from_dict()` as medium for backward compatibility. A present non-string or unsupported value raises `ValueError("invalid task priority")` and fails the entire history load.
4. Add `Task.to_dict()` serialization of the normalized priority; the existing history `version` remains `1`.
5. Add `TaskHistory.open_tasks(priority=None, sort_priority=False)` or two explicit filtering/sorting methods, keeping simple call sites.
6. Add `add --priority/-p` and `list --priority/-p --sort-priority` parsing and human-readable errors.
7. Preserve the existing `done` and `completed` behavior and ensure completion retains priority.

## Post-Design Constitution Re-check

- Pass — no dependencies or architectural additions are introduced.
- Pass — the JSON format remains backward-compatible and no migration service or version bump is required.
- Pass — priority is an additive task attribute, not part of ID allocation or task identity.
- Pass — sorting and filtering remain in-memory operations over loaded history.
- Pass — no destructive operation is included.

## Complexity Tracking

No constitution violations require justification.
