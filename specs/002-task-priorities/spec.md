# Feature Specification: Task Priorities

**Feature Branch**: `[002-task-priorities]`

**Created**: 2026-12-03

**Status**: Draft

**Input**: User description: "给 todo CLI 增加任务优先级功能：添加任务时可以指定优先级（high/medium/low，默认 medium）；list 命令支持按优先级排序或按优先级过滤（如只看 high）；优先级不影响 ID 单调递增、不影响持久化结构稳定性、不提供删除。请沿用 001 的项目宪法约束（Python 3.11+ 标准库、src 布局、JSON 存储、禁止删除任务）。"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Assign a Priority When Recording a Task (Priority: P1)

A developer can add a task with a selected priority so important work is distinguishable immediately. When no priority is supplied, the task is assigned medium priority.

**Why this priority**: Capturing priority at task creation is the foundation for sorting and filtering later.

**Independent Test**: Add tasks with high, medium, low, and unspecified priorities, then verify each task retains the requested priority and the next task ID remains monotonic.

**Acceptance Scenarios**:

1. **Given** a valid task description and priority high, **When** the developer adds the task, **Then** the task is saved with high priority and its normal confirmation is shown.
2. **Given** a valid task description without a priority, **When** the developer adds the task, **Then** the task is saved with medium priority.
3. **Given** an unsupported priority value, **When** the developer attempts to add the task, **Then** the task is rejected with a clear error and no task ID is consumed.

---

### User Story 2 - Sort Unfinished Tasks by Priority (Priority: P2)

A developer can request the unfinished task view ordered by urgency, with high-priority tasks before medium-priority tasks and low-priority tasks last.

**Why this priority**: Priority sorting helps a developer identify the next important task quickly.

**Independent Test**: Add tasks in mixed priority order and request the priority-sorted list; verify the displayed sequence is high, medium, low and retains stable task IDs.

**Acceptance Scenarios**:

1. **Given** unfinished tasks exist with different priorities, **When** the developer requests priority sorting, **Then** tasks are shown in high, medium, low order.
2. **Given** multiple tasks share the same priority, **When** priority sorting is requested, **Then** tasks with the same priority remain in stable ID order.
3. **Given** no unfinished tasks exist, **When** priority sorting is requested, **Then** the existing empty unfinished-task message is shown.

---

### User Story 3 - Filter Unfinished Tasks by Priority (Priority: P3)

A developer can show only unfinished tasks with a selected priority, such as high priority, without changing any stored task data or IDs.

**Why this priority**: Filtering provides a focused view for developers working on a specific urgency level.

**Independent Test**: Add tasks across all priorities and filter for high priority; verify only high-priority unfinished tasks are displayed.

**Acceptance Scenarios**:

1. **Given** unfinished tasks exist across priorities, **When** the developer filters for high priority, **Then** only high-priority unfinished tasks are displayed.
2. **Given** no unfinished task matches the selected priority, **When** the developer requests that filter, **Then** the system reports that no unfinished tasks match that priority.
3. **Given** an unsupported filter priority, **When** the developer requests the filter, **Then** the system rejects it with a clear error.

---

### User Story 4 - Preserve Priority Across Existing Workflows (Priority: P3)

A developer can continue listing, completing, and reviewing completed tasks while priorities remain persistent and do not alter existing completion or ID behavior.

**Why this priority**: Priority must integrate with existing workflows without weakening completed-history preservation or ID stability.

**Independent Test**: Add and complete tasks with priorities, reopen separate terminal sessions, and verify completed and unfinished views preserve task priority without changing IDs.

**Acceptance Scenarios**:

1. **Given** an unfinished task with a priority, **When** the task is completed and reopened in another session, **Then** the task remains preserved with that priority and a completion timestamp.
2. **Given** an existing task record that predates priority support, **When** it is loaded, **Then** it is treated as medium priority without silently changing the task ID or removing the task.
3. **Given** a completed task, **When** normal CLI workflows are used, **Then** it cannot be deleted and remains available in stored history.

---

### Edge Cases

- What happens when priority text has inconsistent capitalization, such as `HIGH` or `High`?
- How are existing stored tasks handled if the priority field is missing or malformed?
- What happens when priority sorting and filtering are requested together?
- How are equal-priority tasks ordered when sorting?
- What happens if priority filtering has no matching unfinished tasks?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST allow an unfinished or completed task record to represent one of exactly three priorities: `high`, `medium`, or `low`.
- **FR-002**: The system MUST assign `medium` priority when an add operation does not specify a priority.
- **FR-003**: The system MUST reject unsupported priority values and provide a concise, user-readable error.
- **FR-004**: The system MUST accept priority case-insensitively and normalize it to the three lowercase stored values.
- **FR-005**: The system MUST persist each task's priority so it remains available across terminal sessions.
- **FR-006**: Existing task records that do not contain a priority field MUST remain readable and be interpreted as `medium` priority.
- **FR-007**: Malformed priority values in stored task records MUST be rejected instead of silently changing or deleting task data.
- **FR-008**: The `list` command MUST support sorting unfinished tasks from high to medium to low.
- **FR-009**: The `list` command MUST support filtering unfinished tasks by `high`, `medium`, or `low`.
- **FR-010**: When sorting and filtering are used together, the system MUST filter by priority and apply priority order to the remaining tasks.
- **FR-011**: Tasks with the same priority MUST retain stable ID order when displayed in a sorted list.
- **FR-012**: Priority selection MUST NOT consume or change the monotonic task ID sequence.
- **FR-013**: Priority operations MUST NOT provide or expose a task deletion command.
- **FR-014**: The system MUST preserve completed tasks and their priority after completion and across application sessions.
- **FR-015**: The system MUST remain compatible with the existing add, list, done, and completed workflows.

### Key Entities

- **Task**: An existing work item extended with a required effective priority of `high`, `medium`, or `low`; priority does not participate in task identity or completion state.
- **Task Priority**: A user-selectable value associated with a task, normalized to one of `high`, `medium`, or `low`.
- **Task History**: The persisted collection of unfinished and completed tasks, including each task's priority, without changing existing history identity or durability behavior.

## Success Criteria *(mandatory)

### Measurable Outcomes

- **SC-001**: A developer can add a task with an explicit priority or use the medium default in one terminal interaction.
- **SC-002**: In a mixed-priority test list of at least 20 unfinished tasks, 100% appear in high-to-low priority order when sorting is requested.
- **SC-003**: Priority filtering returns only matching unfinished tasks in 100% of valid-filter test scenarios.
- **SC-004**: Adding priority to a task does not change or reuse any task ID in 100% of repeated-add and completion tests.
- **SC-005**: Existing task records without a priority remain usable after upgrade, with all missing priorities interpreted as medium.
- **SC-006**: 95% of first-time users can successfully add, sort, and filter by priority without external help.
- **SC-007**: Completed tasks with priorities remain retrievable after reopening the application, with no deletion operation available.

## Assumptions

- The existing project continues to use a local, single-user workflow and no account or network service.
- Priority is an attribute of each task and does not alter task status or completion timestamps.
- `high`, `medium`, and `low` are the complete accepted priority set for this feature.
- Existing task records without a priority field are migrated by treating the missing field as medium for reads; malformed stored priorities are treated as invalid data.
- Priority sorting means descending urgency: high, then medium, then low.
- Same-priority task order follows stable task ID order.
- The command interface will expose explicit priority options without changing the existing add, list, done, and completed command names.
