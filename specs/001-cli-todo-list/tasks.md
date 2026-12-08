# Tasks: CLI Todo List

**Input**: Design documents from `/specs/001-cli-todo-list/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Test-first development is required by the project constitution. Unit and CLI contract tests are included.

**Organization**: Tasks are grouped by user story to support independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- **Every task includes an exact file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize the Python package and test layout.

- [X] T001 Create the source package structure in src/todo/__init__.py, src/todo/__main__.py, src/todo/cli.py, src/todo/models.py, and src/todo/storage.py
- [X] T002 Create the test directories and test entry points in tests/test_models.py, tests/test_storage.py, and tests/test_cli.py
- [X] T003 Configure a local application-data path helper in src/todo/storage.py using only Python 3.11+ standard-library modules

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Implement shared model and persistence behavior required by every user story.

**CRITICAL**: No user story implementation can begin until this phase is complete.

- [X] T004 Write foundational model tests for `Task` and `TaskHistory` in tests/test_models.py, covering data-model.md `Task.id`, `Task.description`, `Task.status`, `Task.created_at`, `Task.completed_at`, `Task History.version`, and `Task History.next_id`
- [X] T005 Implement typed `Task` and `TaskHistory` structures in src/todo/models.py for data-model.md `Task.id`, `Task.description`, `Task.status`, `Task.created_at`, `Task.completed_at`, `Task History.version`, and `Task History.next_id`
- [X] T006 Write JSON persistence tests in tests/test_storage.py for missing files, valid history, malformed JSON, storage-write failures, and temporary directories
- [X] T007 Implement validated UTF-8 JSON load/save behavior in src/todo/storage.py, preserving data-model.md `Task History.tasks` and `Task History.next_id`
- [X] T008 Implement shared CLI argument parsing and error rendering in src/todo/cli.py without third-party dependencies

**Checkpoint**: Foundation ready - user story implementation can begin.

---

## Phase 3: User Story 1 - Quickly Record a Task (Priority: P1) MVP

**Goal**: A developer can add one task quickly from the terminal and receive immediate confirmation.

**Independent Test**: Run `python -m todo add "Review pull request"`, then reopen storage and verify the open task has a stable identifier and persisted description.

### Tests for User Story 1 (REQUIRED)

- [X] T009 [P] [US1] Write unit tests for adding valid, duplicate, and whitespace-only task descriptions in tests/test_models.py and tests/test_storage.py
- [X] T010 [P] [US1] Write CLI contract tests for `add` success and empty-description failure in tests/test_cli.py according to contracts/cli.md

### Implementation for User Story 1

- [X] T011 [US1] Implement task creation and monotonic ID assignment in src/todo/models.py for data-model.md `Task.id`, `Task.description`, `Task.status`, `Task.created_at`, and `Task History.next_id`
- [X] T012 [US1] Implement the `add` command and confirmation/error output in src/todo/cli.py according to contracts/cli.md
- [X] T013 [US1] Wire `python -m todo add` through src/todo/__main__.py and src/todo/cli.py
- [X] T014 [US1] Run User Story 1 tests and correct failures before moving to the next story

**Checkpoint**: User Story 1 is functional and independently testable.

---

## Phase 4: User Story 2 - Review Unfinished Tasks (Priority: P2)

**Goal**: A developer can view every unfinished task in one terminal command.

**Independent Test**: Add open and completed tasks, run `python -m todo list`, and verify that only open tasks are displayed with stable IDs.

### Tests for User Story 2 (REQUIRED)

- [X] T015 [P] [US2] Write unit tests for filtering open tasks and handling an empty history in tests/test_models.py
- [X] T016 [P] [US2] Write CLI contract tests for populated and empty unfinished-task lists in tests/test_cli.py according to contracts/cli.md

### Implementation for User Story 2

- [X] T017 [US2] Implement open-task filtering in src/todo/models.py using data-model.md `Task.status`
- [X] T018 [US2] Implement the `list` command and empty-state output in src/todo/cli.py according to contracts/cli.md
- [X] T019 [US2] Run User Story 2 tests and verify persistence across separate process runs

**Checkpoint**: User Stories 1 and 2 work independently and together.

---

## Phase 5: User Story 3 - Complete and Review a Task (Priority: P3)

**Goal**: A developer can mark an unfinished task complete while retaining it for later review.

**Independent Test**: Complete an open task, verify it disappears from `list`, and verify it appears in `completed` after reopening the terminal.

### Tests for User Story 3 (REQUIRED)

- [X] T020 [P] [US3] Write state-transition tests for valid completion, unknown IDs, duplicate completion, and missing open tasks in tests/test_models.py
- [X] T021 [P] [US3] Write CLI contract tests for `done` success/failure and `completed` success/empty states in tests/test_cli.py according to contracts/cli.md

### Implementation for User Story 3

- [X] T022 [US3] Implement completion state changes in src/todo/models.py for data-model.md `Task.status` and `Task.completed_at`
- [X] T023 [US3] Implement completed-task filtering in src/todo/models.py using data-model.md `Task.status` and `Task.completed_at`
- [X] T024 [US3] Implement the `done` command and not-found/invalid-ID errors in src/todo/cli.py according to contracts/cli.md
- [X] T025 [US3] Implement the `completed` command and empty-state output in src/todo/cli.py according to contracts/cli.md
- [X] T026 [US3] Run User Story 3 tests and verify completed history survives process restarts

**Checkpoint**: All three user stories are independently functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, documentation, and usability checks.

- [X] T027 [P] Add type-check-oriented annotations and remove unnecessary code across src/todo/*.py
- [X] T028 [P] Update usage documentation in quickstart.md or a repository README with the final CLI commands
- [X] T029 Add malformed-storage and inaccessible-storage handling tests in tests/test_storage.py
- [X] T030 Run the complete test suite with `python -m unittest discover -s tests -p "test_*.py"`
- [X] T031 Run every scenario in specs/001-cli-todo-list/quickstart.md and verify it matches the CLI contract
- [X] T032 Confirm no delete command exists and completed data remains available in src/todo/cli.py and src/todo/storage.py

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - blocks every user story
- **User Story 1 (Phase 3)**: Depends on Phase 2 and is the MVP scope
- **User Story 2 (Phase 4)**: Depends on Phase 2; integrates with stored tasks but can be tested independently
- **User Story 3 (Phase 5)**: Depends on Phase 2 and the shared task model; integrates with US1 and US2 but remains independently testable
- **Polish (Phase 6)**: Depends on all requested user stories being complete

### User Story Dependencies

- **US1**: No dependency on US2 or US3
- **US2**: Uses the shared foundation and US1-created task records, but no direct implementation dependency
- **US3**: Uses shared foundation and open-task records, but no direct implementation dependency beyond the model

### Parallel Opportunities

- T002 and T003 can run after T001
- T009 and T010 can run in parallel for US1
- T015 and T016 can run in parallel for US2
- T020 and T021 can run in parallel for US3
- T027 and T028 can run in parallel in the final phase
- Separate user stories may be implemented by separate developers after Phase 2

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phases 1-2.
2. Complete Phase 3 (US1).
3. Run T014 and validate rapid task capture independently.
4. Stop and demo the add-task MVP before proceeding.

### Incremental Delivery

1. Complete Setup and Foundational phases.
2. Add US1: task capture MVP.
3. Add US2: unfinished-task review.
4. Add US3: completion and completed history.
5. Finish cross-cutting validation and polish.

### Parallel Team Strategy

1. Team completes Setup and Foundational together.
2. After the foundation checkpoint:
   - Developer A: US1
   - Developer B: US2
   - Developer C: US3
3. Merge after each story passes its independent test checkpoint.
