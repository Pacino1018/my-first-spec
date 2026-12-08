# Implementation Plan: CLI Todo List

**Branch**: `001-cli-todo-list` | **Date**: 2026-12-02 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-cli-todo-list/spec.md`

## Summary

Build a local command-line todo application that allows one developer to add tasks, list
unfinished tasks, mark tasks complete, and review completed history. The implementation uses
Python 3.11+, only the Python standard library, and a local JSON file for durable storage.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: Python standard library only; no third-party packages

**Storage**: One UTF-8 JSON task-history file in a per-user application data directory

**Testing**: Python `unittest`, including temporary directories and CLI subprocess tests

**Target Platform**: Windows, Linux, and macOS terminals

**Project Type**: Single-project command-line application

**Performance Goals**: Record a task in under 5 seconds of user interaction; list and complete
operations should finish within normal interactive-terminal response time

**Constraints**:
- No third-party runtime dependencies
- All source code must have explicit type annotations
- Completed tasks cannot be deleted through the normal workflow
- Stored data must remain readable across application sessions

**Scale/Scope**: One local developer, with no account or network service; a small personal task
history is the expected scale

## Constitution Check

*GATE: Pass before Phase 0 and re-checked after Phase 1 design.*

- Specification precedes implementation: Pass — a complete specification exists.
- Python 3.11+: Pass — explicitly selected.
- Type annotations: Pass — required by source structure and validation tasks.
- Unit tests for every feature: Pass — test coverage is specified in quickstart and structure.
- Test-first workflow: Pass — implementation tasks will begin from failing unit tests.
- Simple design: Pass — standard-library CLI and one JSON file avoid unnecessary abstractions.
- No third-party dependencies: Pass — standard library only.
- Integration/contract coverage: Pass — CLI contract and subprocess validation are planned.
- Local persistence: Pass — JSON is sufficient for the stated single-user scope.

## Project Structure

### Documentation (this feature)

```text
specs/001-cli-todo-list/
├── plan.md              # This implementation plan
├── research.md          # Phase 0 decisions
├── data-model.md        # Phase 1 task-history model
├── quickstart.md        # End-to-end validation guide
├── contracts/
│   └── cli.md           # Terminal command contract
└── spec.md              # Feature specification
```

### Source Code (repository root)

```text
src/
└── todo/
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

**Structure Decision**: Use a small single-project Python package. `models.py` contains the task
model and state transitions, `storage.py` contains validated JSON persistence, and `cli.py` plus
`__main__.py` contain the terminal interface. This is the simplest structure that separates
behavior from persistence and supports unit testing.

## Complexity Tracking

No constitution violations require justification. The plan intentionally avoids frameworks,
databases, repositories, and dependency injection because they would add complexity without
addressing the current feature requirements.

## Post-Design Constitution Re-check

- The selected design remains simple and direct.
- Python 3.11+ and standard-library dependencies satisfy the technical constraints.
- Data and CLI contracts are explicit and testable.
- Unit-test coverage is planned for models, storage, and CLI behavior.
- Completed-task preservation is represented in both storage and CLI design.

**Phase 1 Status**: Complete.
