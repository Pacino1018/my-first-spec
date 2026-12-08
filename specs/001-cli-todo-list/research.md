# Phase 0 Research: CLI Todo List

## Decision: Python Standard Library CLI

**Decision**: Implement the application with Python 3.11+ using only the standard library.

**Rationale**: The requirements are a local, single-user terminal workflow. Standard library modules
provide argument parsing, JSON persistence, and file-system operations without dependency overhead.

**Alternatives considered**:
- SQLite: rejected because it adds more setup and is unnecessary for a small JSON-backed task history.
- Third-party CLI libraries: rejected because the standard library can satisfy the complete interface.

## Decision: Local JSON Storage

**Decision**: Store tasks in a single JSON file in a per-user application directory.

**Rationale**: JSON is human-readable, requires no database service, persists across terminal sessions,
and can be implemented with the standard library.

**Alternatives considered**:
- Plain text file: rejected because task status and stable identifiers require structured parsing.
- SQLite database: rejected as heavier than needed for a single-user history.

## Decision: Stable Integer IDs

**Decision**: Assign monotonically increasing integer identifiers based on the highest existing ID.

**Rationale**: Integer IDs are fast to type and unambiguous in terminal output. IDs are never reused,
so completed history remains stable.

**Alternatives considered**:
- UUIDs: rejected because they are slow to read and type.
- Reusing IDs after completion: rejected because identifiers may outlive the task view.

## Decision: Completed Tasks Remain in the Same File

**Decision**: Keep unfinished and completed tasks as entries in one JSON task history; completion
changes only the status and completion timestamp.

**Rationale**: This provides a simple, durable history and avoids destructive operations.

**Alternatives considered**:
- Separate active and completed files: rejected because synchronization and malformed-state risk
increase for little benefit.

## Resolved Unknowns

- Storage location: a per-user application data directory.
- Persistence format: UTF-8 JSON.
- Testing: Python `unittest` with temporary directories and subprocess coverage.
- Interface: standard terminal commands.
- Failure behavior: clear stderr errors and non-zero exit codes for invalid operations.
