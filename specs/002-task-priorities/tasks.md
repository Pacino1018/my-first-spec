# Tasks: Task Priorities

**Input**: Design documents from `/specs/002-task-priorities/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Test-first development is required by the project constitution. Unit and CLI contract tests are included.

**Organization**: Tasks are grouped by user story to support independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- - Every task includes an exact file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify the existing CLI package and test layout before priority changes.

- [X] T001 Verify the existing Python 3.11+ source layout in src/todo/__init__.py, src/todo/__main__.py, src/todo/cli.py, src/todo/models.py, and src/todo/storage.py
- [X] T002 Verify the existing unittest layout in tests/test_models.py, tests/test_storage.py, and tests/test_cli.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Implement shared priority typing, validation, JSON compatibility, and malformed-storage behavior required by every user story.

**CRITICAL**: No user story implementation can begin until this phase is complete.

- [X] T003 Add test coverage for allowed priority values, normalization, and legacy missing-priority records in tests/test_models.py
- [X] T004 Add test coverage for priority JSON persistence and malformed stored priority rejection in tests/test_storage.py
- [X] T005 Implement the `TaskPriority` literal type and shared priority normalization/validation in src/todo/models.py for `data-model.md Task.priority`
- [X] T006 Update `Task` serialization and `Task.from_dict()` in src/todo/models.py so new JSON records include `data-model.md Task.priority` while missing fields load as `medium` and malformed present values reject the whole history
- [X] T007 Keep `TaskHistory.version`, `TaskHistory.next_id`, and task ID allocation independent of priority in src/todo/models.py according to `data-model.md Task History.next_id`
- [X] T008 Update JSON load/save handling in src/todo/storage.py to propagate priority validation failures without rewriting malformed storage

**Checkpoint**: Priority foundation is ready for independent user-story implementation.

---

## Phase 3: User Story 1 - Assign a Priority When Recording a Task (Priority: P1) MVP

**Goal**: A developer can add a task with high, medium, or low priority, with medium as the default.

**Independent Test**: Add high, low, and default-priority tasks, verify persisted values, invalid priority rejection, and unchanged monotonic IDs.

### Tests for User Story 1 (REQUIRED)

- [X] T009 [P] [US1] Write model tests for explicit priorities, default medium, invalid priority, and ID preservation in tests/test_models.py for `data-model.md Task.priority` and `data-model.md Task History.next_id`
- [X] T010 [P] [US1] Write CLI contract tests for `add --priority`, `add -p`, default medium, invalid priority, and confirmation output in tests/test_cli.py according to contracts/cli.md
- [X] T011 [P] [US1] Write storage round-trip tests for explicit priorities and missing legacy priority fields in tests/test_storage.py

### Implementation for User Story 1

- [X] T012 [US1] Extend `Task.create()` and `TaskHistory.add()` in src/todo/models.py to accept and normalize `data-model.md Task.priority` without changing ID allocation
- [X] T013 [US1] Add `--priority/-p` to the `add` parser and implement medium-default validation/output in src/todo/cli.py according to contracts/cli.md
- [X] T014 [US1] Wire add-priority behavior through src/todo/__main__.py and src/todo/cli.py without changing existing command entry points
- [X] T015 [US1] Run User Story 1 tests and correct failures before moving to sorting and filtering

**Checkpoint**: User Story 1 is functional and independently testable.

---

## Phase 4: User Story 2 - Sort Unfinished Tasks by Priority (Priority: P2)

**Goal**: A developer can display unfinished tasks in high, medium, low priority order.

**Independent Test**: Add mixed-priority tasks and run `python -m todo list --sort-priority`; verify high-to-low order, stable ID order within each priority, and unchanged empty-state behavior.

### Tests for User Story 2 (REQUIRED)

- [X] T016 [P] [US2] Write model tests for high-to-low sorting and stable ID order within equal priorities in tests/test_models.py for `data-model.md Task.priority`
- [X] T017 [P] [US2] Write CLI contract tests for `list --sort-priority`, populated output, and empty-list output in tests/test_cli.py according to contracts/cli.md

### Implementation for User Story 2

- [X] T018 [US2] Implement priority-ranked unfinished-task sorting in src/todo/models.py using `data-model.md Task.priority` and stable ascending ID order
- [X] T019 [US2] Add `--sort-priority` parsing and priority-aware list output in src/todo/cli.py according to contracts/cli.md
- [X] T020 [US2] Run User Story 2 tests independently before moving to filtering

**Checkpoint**: User Stories 1 and 2 work independently and together.

---

## Phase 5: User Story 3 - Filter Unfinished Tasks by Priority (Priority: P3)

**Goal**: A developer can show only unfinished tasks matching a selected priority.

**Independent Test**: Add mixed-priority tasks and run `python -m todo list --priority high`; verify only matching open tasks are shown and invalid/no-match states are clear.

### Tests for User Story 3 (REQUIRED)

- [X] T021 [P] [US3] Write model tests for filtering open tasks by `data-model.md Task.priority` and stable ID output
- [X] T022 [P] [US3] Write CLI contract tests for `list --priority`, `list -p`, invalid filter values, no-match output, and combined filter-plus-sort behavior in tests/test_cli.py according to contracts/cli.md

### Implementation for User Story 3

- [X] T023 [US3] Implement priority filtering for unfinished tasks in src/todo/models.py using `data-model.md Task.priority`
- [X] T024 [US3] Add `--priority/-p` filtering and combined sorting behavior to `list` in src/todo/cli.py according to contracts/cli.md
- [X] T025 [US3] Run User Story 3 tests and verify filtering never changes IDs or task storage

**Checkpoint**: User Stories 1, 2, and 3 work independently and together.

---

## Phase 6: User Story 4 - Preserve Priority Across Existing Workflows (Priority: P3)

**Goal**: Priority remains durable across add, list, done, completed, and process restart workflows without enabling deletion.

**Independent Test**: Add and complete prioritized tasks, reopen separate process runs, verify priorities remain persisted, malformed priority loads fail safely, and no delete command exists.

### Tests for User Story 4 (REQUIRED)

- [X] T026 [P] [US4] Add model and storage tests for legacy missing priority, malformed priority whole-load failure, and completion priority preservation in tests/test_models.py and tests/test_storage.py
- [X] T027 [P] [US4] Add CLI subprocess or temporary-directory tests for completed priority persistence and absence of delete behavior in tests/test_cli.py according to contracts/cli.md

### Implementation for User Story 4

- [X] T028 [US4] Preserve `data-model.md Task.priority` in `Task.complete()` and completed-task serialization in src/todo/models.py
- [X] T029 [US4] Ensure `done` and `completed` consume priority-bearing history and never expose a deletion command in src/todo/cli.py
- [X] T030 [US4] Verify malformed stored priority values produce a non-zero CLI error and never rewrite storage in src/todo/storage.py
- [X] T031 [US4] Run User Story 4 process-restart tests and verify completed priority history survives separate runs

**Checkpoint**: All priority user stories are independently functional and preserve existing workflows.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, documentation, and usability checks.

- [ ] T032 [P] Remove unnecessary code and add explicit type annotations across src/todo/*.py
- [ ] T033 [P] Update specs/002-task-priorities/quickstart.md or repository documentation with final priority CLI examples
- [ ] T034 Run the complete test suite with `python -m unittest discover -s tests -p "test_*.py"`
- [ ] T035 Run every scenario in specs/002-task-priorities/quickstart.md and verify CLI contract behavior
- [ ] T036 Confirm no delete/remove/clear command exists and priority-bearing completed data remains available

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; verify existing package layout
- **Foundational (Phase 2)**: Depends on Setup; blocks every user story
- **User Story 1 (Phase 3)**: Depends on Foundational; MVP scope
- **User Story 2 (Phase 4)**: Depends on Foundational and US1 priority records
- **User Story 3 (Phase 5)**: Depends on Foundational and US1 priority records
- **User Story 4 (Phase 6)**: Depends on Foundational and US1 completion integration
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **US1**: No dependency on US2-US4 beyond the shared foundation
- **US2**: Uses shared priority model and US1-created records, independently testable
- **US3**: Uses shared priority model and US1-created records, independently testable
- **US4**: Uses shared priority persistence and existing done/completed workflows

### Parallel Opportunities

- T003 and T004 can run in parallel during the foundation test phase
- T009, T010, and T011 can run in parallel for US1
- T016 and T017 can run in parallel for US2
- T021 and T022 can run in parallel for US3
- T026 and T027 can run in parallel for US4
- T032 and T033 can run in parallel in Polish

## Parallel Example: User Story 1

```text
Task: T009 model tests in tests/test_models.py
Task: T010 CLI contract tests in tests/test_cli.py
Task: T011 storage tests in tests/test_storage.py
```

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phases 1-2.
2. Complete Phase 3: US1 priority assignment.
3. Run T015 and stop for independent MVP validation.

### Incremental Delivery

1. Add foundational priority validation and legacy compatibility.
2. Add US1 priority assignment.
3. Add US2 priority sorting.
4. Add US3 priority filtering.
5. Add US4 persistence and workflow preservation.
6. Finish cross-cutting validation.

---

## Notes

- [P] tasks use different files and have no dependency on unfinished tasks.
- User story tasks carry [US1]-[US4] labels.
- Tests precede implementation within each story.
- Exact constrained-field citations use `data-model.md` Task.priority and Task History.next_id.
- No task adds or preserves a delete/remove/clear command.
