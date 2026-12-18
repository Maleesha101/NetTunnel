# Contributing to NetTunnel

Thank you for contributing to NetTunnel! This document describes the project's
contribution conventions.

## Branch strategy

- `main` — stable development branch.
- `develop` — integration branch (when created).
- `feat/<feature-name>` — new functionality.
- `fix/<issue-name>` — bug fixes.
- `refactor/<component-name>` — refactoring.
- `docs/<documentation-name>` — documentation changes.
- `test/<test-name>` — test-related work.

Never work directly on `main`.

## GitHub issues

For every meaningful implementation task, create or update a GitHub issue with:

1. A descriptive title.
2. The expected outcome.
3. Acceptance criteria.
4. Dependencies.
5. A milestone reference.

Group related issues into logical milestones.

## Commits

Use Conventional Commits:

- `feat:` — new feature
- `fix:` — bug fix
- `docs:` — documentation changes
- `test:` — tests
- `build:` — build/CI changes
- `ci:` — CI changes
- `chore:` — maintenance

Example: `feat(provider): add provider CRUD`

## Pull requests

PR descriptions must include:

- What changed.
- Why it changed.
- Main implementation details.
- Tests performed.
- Known limitations.
- Related issues.

Keep PRs focused and reviewable.

## Code quality

- Type annotations for public functions.
- Small, reusable functions.
- No broad exception handling that hides errors.
- No hardcoded credentials.
- Run `ruff check` and `pytest` before pushing.

## Reporting blockers

If a task cannot proceed because of missing credentials, unavailable
dependencies, unclear destructive operations, or a required external decision,
record the blocker in the corresponding GitHub issue and continue with other
work.

## Security

Never commit credentials, API keys, UUID secrets, private keys, or personal
configuration files. Never bundle unverified proxy-engine binaries.
