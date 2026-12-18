# NetTunnel

NetTunnel is a Linux desktop application for managing legitimate proxy connections and keeping a manually maintained reference catalogue of mobile providers and data packages.

It supports:
- V2Ray and Xray proxy engines.
- Application-level proxy configuration and system-wide TUN routing.
- Manual provider and package catalogue management.
- Import/export of user-owned proxy profiles.
- Connection status, traffic counters, diagnostics, and clear billing warnings.

> **Important:** NetTunnel does not discover carrier-specific hosts, spoof Host/SNI values, disguise arbitrary traffic as zero-rated app traffic, or bypass mobile-provider billing controls. A provider/package entry is informational only. Proxy traffic may consume normal data or incur charges according to the operator's terms.

## Project status

Milestone 0 (engineering foundation) is implemented: project configuration,
logging infrastructure, Ruff linting, mypy configuration, Pytest, GitHub
Actions CI, and an initial PySide6 application shell. See the
[Implementation roadmap](docs/IMPLEMENTATION_ROADMAP.md).

## Supported platform

- Initial target: Ubuntu 22.04 LTS and 24.04 LTS (x86_64).
- Python 3.11+.
- PySide6 desktop UI.
- V2Ray and Xray as separately installed external proxy engines.
- Linux TUN support requires suitable kernel support and elevated privileges.

Other Debian-based distributions may work but are not part of the initial acceptance target.

## Quick start (planned)

The commands below describe the intended developer workflow; implementation files will be added incrementally.

```bash
git clone https://github.com/<your-account>/NetTunnel.git
cd NetTunnel

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m nettunnel
```

## Main screens

1. **Dashboard** — active engine, connection state, selected profile, session traffic.
2. **Providers** — add/edit provider records and notes.
3. **Packages** — maintain package name, price, quota, validity, included applications, and source notes.
4. **Proxy Profiles** — import, validate, edit, and select user-authorized V2Ray/Xray profiles.
5. **Connections** — connect/disconnect, choose app-proxy or TUN mode, inspect logs.
6. **Diagnostics** — engine availability, config validation, DNS status, route status, and connectivity checks.
7. **Settings** — engine paths, safe defaults, logging, and catalogue backup/restore.

## Safety and privacy

- Never store proxy credentials in plaintext logs.
- Restrict configuration file permissions (target `0600` where secrets are present).
- Do not run the GUI as root.
- Use a small privileged helper or a carefully scoped system service for TUN setup.
- Display a clear warning before enabling system-wide routing.
- Provide a kill-switch option only after its routing and recovery behaviour is thoroughly tested.
- Do not automatically change APN, carrier settings, DNS, or firewall policy without explicit user consent.
- Do not claim that a package covers proxy traffic. Show the operator's terms/source and advise users to confirm billing with the provider.

## Documentation

- [Project specification](docs/PROJECT_SPECIFICATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Implementation roadmap](docs/IMPLEMENTATION_ROADMAP.md)
- [Manual catalogue schema](data/catalog.schema.json)

## Development principles

- Safe defaults and explicit user consent.
- No hidden network changes.
- Separate UI, domain logic, engine adapters, and privileged operations.
- Validate all imported configuration before execution.
- Keep provider/package catalogue data separate from proxy connection profiles.
- Make failures observable and recoverable.

## License

Choose a license before public release. MIT is suitable for a permissive community project, but confirm dependency and contribution requirements first.
