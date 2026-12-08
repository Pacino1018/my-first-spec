<!-- Sync Impact Report
- Version change: 1.0.0 → 1.1.0
- Modified principles:
  - III. Test-First Development (NON-NEGOTIABLE) — unit tests are mandatory for every feature
  - V. Simplicity, Observability, and Maintainability — explicit prohibition of over-design
- Added sections: none
- Removed sections: none
- Added constraints:
  - All code MUST use Python 3.11 or newer
  - All code MUST include type annotations
- Deferred TODOs:
  - RATIFICATION_DATE requires confirmation of the original adoption date
-->

# My-First-Spec Constitution

## Core Principles

### I. Specification Before Implementation

Implementation MUST begin only after a clear specification defines the user outcome,  
scope, acceptance criteria, and constraints. Ambiguities that materially affect behavior  
MUST be resolved or explicitly documented before work proceeds. This keeps code changes  
traceable to agreed requirements.

### II. Library-First and Reusable Design

A feature MUST be designed as a coherent, reusable unit with a focused responsibility,  
clear inputs and outputs, and independently testable behavior. Organizational structure  
alone is not sufficient justification for a feature. Public behavior MUST be documented  
where another module or user will depend on it.

### III. Test-First Development (NON-NEGOTIABLE)

Tests MUST be written and approved before production implementation for behavior that is  
being added or changed. The test-first cycle MUST be: write a failing test, implement the  
smallest change that satisfies it, and verify the result before refactoring. Every feature  
MUST have corresponding unit tests covering its primary behavior and meaningful edge cases.  
Regressions MUST be covered by tests that isolate the affected behavior.

### IV. Integration and Contract Testing

Changes to public interfaces, persisted data, inter-component communication, or shared  
schemas MUST include integration or contract coverage. Tests MUST verify the observable  
contract rather than implementation details alone. Cross-boundary failures and invalid  
inputs MUST be handled explicitly.

### V. Simplicity, Observability, and Maintainability

Designs MUST remain simple and direct; unnecessary abstractions, dependencies, speculative  
generalization, and other forms of over-design are prohibited. Human-readable errors and  
structured logs MUST be provided for significant state changes and failure paths. Breaking  
changes MUST use a documented migration path and follow semantic versioning.

## Additional Constraints

All source code MUST use Python 3.11 or a newer Python 3 release. Public and private functions,  
methods, and module-level variables where useful MUST have explicit type annotations. Generic  
types, protocol types, and third-party type information MUST be used when they improve clarity  
without introducing unnecessary abstraction.

Source code and documentation MUST be kept consistent. Secrets, credentials, and machine-  
specific configuration MUST NOT be committed. Dependencies MUST be justified by a concrete  
need, and unsupported or unmaintained dependencies SHOULD be replaced or isolated. Generated  
artifacts MUST be reproducible from the repository's declared tools and configuration.

## Development Workflow

Every feature MUST include unit tests before it is considered complete. Every change MUST include  
a concise description of intent, affected behavior, validation performed, and any migration or  
compatibility considerations. Pull requests or review records MUST verify that specifications,  
tests, documentation, and constitution principles are satisfied before approval. Quality gates  
MUST include relevant automated tests, lint or static checks, and a successful build when  
applicable. Complexity MUST be justified against the simplest viable alternative.

## Governance

This constitution supersedes conflicting informal practices for this project. Amendments require  
a documented proposal, a version increment according to semantic versioning, migration guidance  
for incompatible changes, and review before adoption. MAJOR increments are required for backward-  
incompatible governance changes or principle removals/redefinitions. MINOR increments are required  
for new or materially expanded principles or sections. PATCH increments are required for wording,  
clarification, typo, or other non-semantic refinements.

All changes MUST pass a constitution compliance review. Reviewers MUST verify that requirements  
are testable, implementation remains proportionate to the specification, and exceptions are  
explicitly recorded. Runtime development guidance MUST remain consistent with this constitution.

**Version**: 1.1.0 | **Ratified**: TODO(RATIFICATION_DATE): confirm the original adoption date | **Last Amended**: 2026-12-02
