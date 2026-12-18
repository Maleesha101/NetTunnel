# NetTunnel — Architecture

## 1. Architectural style

Use a **modular monolith** for the first release. Keep boundaries explicit so the UI, catalogue, proxy engine adapters, and privileged networking can evolve independently without premature microservices.

```mermaid
flowchart TB
    UI[PySide6 UI] --> APP[Application services]
    APP --> CAT[Provider/package catalogue]
    APP --> PROF[Proxy profile manager]
    APP --> CONN[Connection manager]
    APP --> DIAG[Diagnostics]
    CONN --> ADAPT[Engine adapter interface]
    ADAPT --> V2[V2Ray adapter]
    ADAPT --> XR[Xray adapter]
    V2 --> PROC[Managed engine process]
    XR --> PROC
    CONN --> TUN[TUN orchestration]
    TUN --> HELPER[Scoped privileged helper]
    CAT --> DB[(SQLite database)]
    PROF --> STORE[Encrypted/permission-restricted profile store]
    DIAG --> LOG[Redacted logs]
```

## 2. Technology choices

| Layer | Choice | Reason |
|---|---|---|
| Language | Python 3.11+ | Fast iteration and Linux integration |
| Desktop UI | PySide6 | Mature Qt desktop toolkit |
| Persistence | SQLite + SQLModel or SQLAlchemy | Local-first structured data |
| Validation | Pydantic | Strict data validation |
| Process control | Python subprocess/async wrapper | Manage external engine lifecycle |
| Proxy engines | V2Ray and Xray | User-selectable external engines |
| TUN | Linux TUN interface + scoped helper | System-wide routing |
| Tests | pytest + pytest-qt | Unit and UI tests |
| Packaging | Debian package/AppImage later | Ubuntu distribution |

Keep the exact database ORM and async strategy as implementation decisions; avoid coupling domain models to UI widgets.

## 3. Suggested source tree

```text
NetTunnel/
├── README.md
├── pyproject.toml
├── requirements.txt
├── nettunnel/
│   ├── __init__.py
│   ├── __main__.py
│   ├── app.py
│   ├── domain/
│   │   ├── models.py
│   │   ├── enums.py
│   │   └── errors.py
│   ├── application/
│   │   ├── provider_service.py
│   │   ├── package_service.py
│   │   ├── profile_service.py
│   │   ├── connection_service.py
│   │   └── diagnostics_service.py
│   ├── infrastructure/
│   │   ├── database/
│   │   ├── process/
│   │   ├── engines/
│   │   │   ├── base.py
│   │   │   ├── v2ray.py
│   │   │   └── xray.py
│   │   ├── networking/
│   │   │   ├── proxy_listener.py
│   │   │   ├── tun_manager.py
│   │   │   └── privileged_client.py
│   │   └── logging/
│   │       └── redaction.py
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── pages/
│   │   ├── dialogs/
│   │   └── viewmodels/
│   └── resources/
├── data/
│   └── catalog.schema.json
├── docs/
│   ├── PROJECT_SPECIFICATION.md
│   ├── ARCHITECTURE.md
│   └── IMPLEMENTATION_ROADMAP.md
├── tests/
│   ├── unit/
│   ├── integration/
│   └── ui/
└── scripts/
```

## 4. Core modules

### Domain
Owns provider, package, proxy profile, connection session, engine type, and connection mode models. It must not import PySide6 or invoke system commands.

### Application services
Orchestrate use cases and enforce rules:
- `ProviderService`: provider CRUD.
- `PackageService`: package CRUD and provider association.
- `ProfileService`: import, validate, redact, and store profiles.
- `ConnectionService`: connect/disconnect lifecycle.
- `DiagnosticsService`: health checks and redacted reports.

### Engine adapter interface
Define a common contract:
- `detect()`
- `version()`
- `validate(config)`
- `start(config, mode)`
- `stop()`
- `status()`
- `read_logs()`

V2Ray and Xray adapters implement this contract. Do not assume all config features are identical; validate engine-specific capabilities and report unsupported options.

### Connection manager
Owns the state machine:

```text
DISCONNECTED -> VALIDATING -> STARTING -> CONNECTED
      ^              |           |           |
      |              v           v           v
      +----------- FAILED <---- STOPPING <----+
```

Requirements:
- Reject concurrent start requests.
- Validate before process launch.
- Capture process exit and stderr.
- Apply bounded startup timeout.
- Stop cleanly, then force terminate only as a last resort.
- Ensure cleanup runs after exceptions and application shutdown.

### TUN orchestration
The UI process must not run as root. A narrowly scoped helper handles only required network operations. The helper should accept structured, validated requests—not arbitrary shell strings.

TUN startup is a transaction:
1. Capture current interface/route/DNS state.
2. Validate the selected engine/profile and TUN parameters.
3. Request privileged setup.
4. Confirm interface and route state.
5. Mark session active only after verification.
6. On failure/disconnect, restore captured state.
7. If rollback fails, surface recovery steps and preserve diagnostic evidence.

No TUN implementation should be released until rollback and forced-process-termination tests pass.

## 5. Data and configuration separation

Keep three stores separate:

1. **Catalogue database:** provider/package metadata, no secrets.
2. **Proxy profile store:** connection configuration and credentials; restrictive permissions and optional OS keyring integration.
3. **Runtime state:** active session, engine PID, temporary TUN details; ephemeral and cleaned on shutdown.

Provider/package selection is descriptive metadata only. It must not be an input to profile generation, DNS, routing, transport, headers, or SNI.

## 6. Security model

- Run the desktop app as the logged-in user.
- Use least privilege for network setup.
- Validate all imported files and reject malformed/unsupported schemas.
- Avoid shell interpolation; pass argument arrays to subprocesses.
- Redact UUIDs, passwords, tokens, private keys, and sensitive query parameters from logs.
- Set restrictive file permissions for profile/config files.
- Do not expose local proxy listeners on all interfaces by default; bind to loopback unless the user explicitly changes it.
- Require confirmation before TUN routing or firewall changes.
- Never silently overwrite system DNS or firewall configuration.
- Do not auto-update binaries without user approval and signature/checksum verification.

## 7. Observability

Structured events should include timestamp, severity, component, event code, and redacted details. Avoid logging full imported configurations.

Key events:
- `ENGINE_DETECTED`
- `PROFILE_VALIDATION_FAILED`
- `CONNECTION_START_REQUESTED`
- `ENGINE_STARTED`
- `TUN_SETUP_VERIFIED`
- `CONNECTION_STOPPED`
- `ROUTE_ROLLBACK_FAILED`

## 8. Testing strategy

- Unit tests for models, validation, catalogue services, and redaction.
- Adapter contract tests using fake engine binaries.
- Integration tests using local test proxies in an isolated environment.
- TUN tests in disposable VMs/network namespaces, never on a developer's primary network.
- UI tests for connect/disconnect state, warning visibility, and catalogue CRUD.
- Fault-injection tests for engine crash, timeout, app termination, and rollback failure.
