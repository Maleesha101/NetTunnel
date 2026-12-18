# NetTunnel — Implementation Roadmap

A staged plan that prioritizes a useful non-privileged MVP before enabling system-wide networking.

## Milestone 0 — Repository and engineering baseline

**Deliverables**
- Repository structure and `pyproject.toml`.
- Python environment and lint/test tooling.
- README, specification, architecture, roadmap.
- Issue labels and contribution conventions.

**Tasks**
1. Create repository and initial documentation commit.
2. Add Python package entry point.
3. Configure pytest, Ruff, mypy (or pyright), and pre-commit.
4. Add CI for linting and unit tests.
5. Define supported Ubuntu versions and dependency policy.

**Exit criteria**
- Fresh virtual environment installs successfully.
- CI runs on every pull request.
- `python -m nettunnel` launches a placeholder window.

## Milestone 1 — Desktop shell and domain model

**Deliverables**
- Main window and navigation.
- Domain models and enums.
- SQLite persistence layer.

**Tasks**
1. Build dashboard, Providers, Packages, Profiles, Connections, Diagnostics, Settings pages.
2. Define provider/package/profile/session models.
3. Add database migrations.
4. Implement provider and package CRUD.
5. Add catalogue import/export and schema validation.

**Exit criteria**
- Users can manage provider/package records locally.
- Catalogue selection has no effect on proxy configuration.
- Unit tests cover validation and persistence.

## Milestone 2 — Engine detection and profile management

**Deliverables**
- V2Ray/Xray engine selection.
- Binary detection and version reporting.
- Profile import and validation.

**Tasks**
1. Define `EngineAdapter` interface.
2. Implement V2Ray adapter detection/version/config validation.
3. Implement Xray adapter detection/version/config validation.
4. Add profile import preview and validation errors.
5. Add secret-safe profile storage and redaction.
6. Add engine compatibility tests.

**Exit criteria**
- Both engines can be detected independently.
- Invalid profiles are rejected before execution.
- Secrets do not appear in logs or exported diagnostics.

## Milestone 3 — Application-proxy connection mode

**Deliverables**
- Connect/disconnect lifecycle.
- Local SOCKS/HTTP endpoint visibility.
- Session status and basic traffic/health indicators.

**Tasks**
1. Implement process supervisor with bounded startup timeout.
2. Add connection state machine.
3. Add start/stop controls and process crash handling.
4. Provide a local-only proxy endpoint where supported by the imported profile.
5. Add connectivity and DNS diagnostics.
6. Document manual application proxy configuration.

**Exit criteria**
- User can connect and disconnect with either supported engine.
- UI remains responsive while the engine runs.
- Failed startup leaves no orphaned process.
- Local listener binds to loopback by default.

## Milestone 4 — TUN mode design and safe implementation

**Deliverables**
- Threat model and helper protocol.
- Privileged helper prototype.
- TUN setup, verification, teardown, and rollback.

**Tasks**
1. Document exact privileged operations and permissions.
2. Design structured IPC request/response schema.
3. Implement helper with strict allow-list validation.
4. Capture original route and DNS state before changes.
5. Implement transactional setup and rollback.
6. Add watchdog and forced-termination recovery.
7. Test only in disposable VMs or isolated network namespaces.

**Exit criteria**
- No root GUI.
- No arbitrary command execution through helper.
- Every failure path restores previous network state or provides verified recovery steps.
- TUN mode remains hidden/experimental until all fault-injection tests pass.

## Milestone 5 — Diagnostics, UX hardening, and documentation

**Deliverables**
- Diagnostics page.
- Redacted support bundle.
- User and troubleshooting documentation.

**Tasks**
1. Add engine health and config status.
2. Add DNS and route checks.
3. Add redacted log viewer/export.
4. Improve accessibility and keyboard navigation.
5. Add clear warnings for system-wide routing and mobile-data charges.
6. Add backup/restore and migration tests.

**Exit criteria**
- Diagnostics do not expose secrets.
- Billing warning is visible in package and connection flows.
- Users can recover from ordinary connection failures without reinstalling.

## Milestone 6 — Packaging and release candidate

**Deliverables**
- Ubuntu package or AppImage.
- Release notes and install/uninstall guide.
- Reproducible release checks.

**Tasks**
1. Choose packaging format based on dependency and privileged-helper requirements.
2. Package application without bundling unverified engine binaries.
3. Document installation of V2Ray/Xray from trusted upstream sources.
4. Sign release artifacts and publish checksums.
5. Test install, upgrade, uninstall, and rollback on clean Ubuntu VMs.

**Exit criteria**
- Clean install and uninstall pass.
- No privileged service remains after uninstall unless explicitly retained.
- Release documentation lists known limitations and supported engine versions.

## Suggested issue breakdown

| Epic | Example issues |
|---|---|
| App foundation | project scaffold, CI, navigation shell |
| Catalogue | provider CRUD, package CRUD, source metadata, backup/restore |
| Engine adapters | adapter interface, V2Ray detection, Xray detection |
| Profiles | import preview, validation, secure storage, redaction |
| App proxy | process supervisor, connection state machine, diagnostics |
| TUN | helper protocol, route snapshot, setup, rollback, fault injection |
| Release | packaging, signing, install guide, release checklist |

## Recommended execution order

Do not begin with TUN. Complete Milestones 0–3 first and test application-proxy mode thoroughly. TUN mode changes system networking and should be treated as a separate security-sensitive milestone.
