# NetTunnel — Project Specification

**Version:** 0.1  
**Status:** Initial product baseline  
**Target:** Ubuntu desktop  
**Product type:** Local-first proxy profile and connection manager

## 1. Product overview

NetTunnel gives Linux users a desktop interface to manage legitimate proxy connections through V2Ray or Xray. It also provides a manually maintained reference catalogue for mobile providers and their advertised packages.

The provider/package catalogue is deliberately separate from proxy routing. Selecting a provider or package must never alter traffic headers, SNI, destinations, routing rules, or proxy transport in an attempt to obtain zero-rated access.

## 2. Goals

1. Provide a simple GUI for creating, importing, validating, and managing proxy profiles.
2. Support both V2Ray and Xray through a common engine-adapter interface.
3. Offer two connection modes:
   - **Application proxy:** configure a supported application or expose a local SOCKS/HTTP proxy endpoint for the user to configure manually.
   - **System TUN:** route system traffic through a TUN interface after explicit confirmation and privileged setup.
4. Let users manually maintain providers and package information.
5. Show connection state, session traffic, engine logs, and useful diagnostics.
6. Explain that carrier package eligibility is determined by the operator and that proxy use may incur standard data charges.

## 3. Non-goals and prohibited functionality

NetTunnel will not:
- Discover or scrape carrier-specific zero-rated hostnames, IP ranges, SNI values, or payloads.
- Generate spoofed Host/SNI headers or carrier-specific tunnelling payloads.
- Make arbitrary websites appear to be included apps in a mobile package.
- Circumvent provider billing, access controls, quotas, or terms.
- Advertise any proxy as free or zero-rated based on a package selection.
- Automatically modify APN settings or carrier configuration.
- Provide an operator-specific “bypass mode”.

## 4. Users and primary workflows

### User A — Proxy user
1. Installs V2Ray or Xray, or points NetTunnel to an existing binary.
2. Imports a profile they own or are authorized to use.
3. Chooses app-proxy or TUN mode.
4. Reviews the route and billing warning.
5. Connects, monitors the session, and disconnects.

### User B — Catalogue maintainer
1. Adds a provider record.
2. Adds one or more package records.
3. Enters included apps, quota, validity, price, notes, and source URL/date.
4. Reviews the record and manually updates it when operator terms change.
5. Exports a backup.

### User C — Troubleshooting user
1. Opens Diagnostics.
2. Checks engine binary/version and configuration validity.
3. Checks local proxy listener, DNS resolution, TUN state, and default route.
4. Exports a redacted diagnostic report.

## 5. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Display V2Ray and Xray as selectable engines | Must |
| FR-02 | Detect configured engine executable and version | Must |
| FR-03 | Import supported user-owned profile formats | Must |
| FR-04 | Validate profile syntax before starting an engine | Must |
| FR-05 | Start, stop, and report engine process state | Must |
| FR-06 | Provide local SOCKS5 and/or HTTP proxy endpoint where supported by profile | Must |
| FR-07 | Provide a TUN mode with explicit privilege and route confirmation | Must |
| FR-08 | Restore previous network routes on disconnect or failure | Must |
| FR-09 | Add/edit/archive providers in a local catalogue | Must |
| FR-10 | Add/edit/archive package records under providers | Must |
| FR-11 | Keep catalogue selection independent from proxy configuration | Must |
| FR-12 | Display traffic counters when available | Should |
| FR-13 | Show engine logs with secret redaction | Must |
| FR-14 | Run connectivity and DNS diagnostics | Should |
| FR-15 | Export/import catalogue backups | Should |
| FR-16 | Export redacted diagnostics | Should |
| FR-17 | Warn that package selection does not guarantee proxy eligibility | Must |
| FR-18 | Provide a manual disconnect and recovery path | Must |

## 6. Non-functional requirements

- **Security:** no root GUI; least-privilege TUN helper; strict file permissions; secret redaction.
- **Reliability:** failed startup must not leave stale routes or interfaces.
- **Usability:** common connect/disconnect actions should be reachable from the dashboard.
- **Portability:** isolate engine-specific behaviour behind adapters.
- **Maintainability:** type-annotated Python, modular packages, tests, and documented schemas.
- **Privacy:** catalogue and profiles remain local by default; no telemetry in MVP.
- **Accessibility:** keyboard navigation, clear status text, and readable contrast.
- **Performance:** idle UI should remain responsive; engine output must be read asynchronously.

## 7. User interface requirements

### Dashboard
- Engine and version.
- Selected profile.
- Connection mode.
- Connection state.
- Session upload/download counters, if available.
- Connect/disconnect controls.
- Persistent billing/scope warning.

### Provider and package catalogue
Provider fields:
- `id`, `name`, `country`, `website`, `support_url`, `notes`, `last_reviewed`.

Package fields:
- `id`, `provider_id`, `name`, `price`, `currency`, `quota`, `quota_unit`, `validity`, `included_apps`, `fair_use_policy`, `terms_url`, `source_url`, `source_checked_at`, `notes`, `active`.

All package records must be user-entered. The UI should display “Informational only — confirm current terms with provider”.

### Proxy profile manager
- Profile name and engine.
- Import/export.
- Profile validation.
- Connection mode availability.
- Credential-safe editing.
- Profile deletion with confirmation.

### Diagnostics
- Engine binary detection.
- Config validation result.
- Local listener status.
- DNS resolution result.
- TUN interface and route status (TUN mode only).
- Redacted logs and report export.

## 8. Data model

### Provider
```json
{
  "id": "provider-example",
  "name": "Example Mobile",
  "country": "Sri Lanka",
  "website": "https://example.invalid",
  "support_url": "",
  "notes": "",
  "last_reviewed": "2026-12-18"
}
```

### Package
```json
{
  "id": "package-example",
  "provider_id": "provider-example",
  "name": "Example Social Package",
  "price": 0,
  "currency": "LKR",
  "quota": null,
  "quota_unit": "GB",
  "validity": "",
  "included_apps": ["Example App"],
  "fair_use_policy": "",
  "terms_url": "",
  "source_url": "",
  "source_checked_at": "",
  "notes": "Manually entered; verify current terms.",
  "active": true
}
```

The example values are placeholders, not real offers.

## 9. Acceptance criteria for MVP

- A user can launch the application without root privileges.
- The user can choose V2Ray or Xray and see whether the binary is available.
- The user can import a valid profile, receive actionable validation feedback, and start/stop the engine.
- Application-proxy mode exposes the configured local endpoint without silently changing system-wide routing.
- TUN mode requires explicit confirmation, performs privileged setup through a scoped mechanism, and restores routes on disconnect.
- The user can create/edit providers and packages manually.
- Selecting a package never changes proxy configuration or routing.
- The UI clearly states that proxy traffic may be billed as ordinary data.
- Logs and exported diagnostics redact credentials and tokens.

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| TUN setup breaks connectivity | transactional route changes, rollback, watchdog, recovery instructions |
| Imported profile contains unsafe values | schema validation, preview, warnings, no automatic execution on import |
| Credentials leak in logs | structured redaction and tests with secret fixtures |
| Engine versions behave differently | adapter contract and compatibility tests |
| Package terms become outdated | source URL, checked date, manual review reminders |
| User assumes package selection makes proxy free | persistent warning and strict separation of catalogue and routing |

## 11. MVP release boundary

MVP includes engine detection, profile import/validation, application proxy mode, manual catalogue, basic diagnostics, and safe process lifecycle. TUN support should be enabled only after route rollback and failure-recovery tests pass.
