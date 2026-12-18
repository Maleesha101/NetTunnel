"""Package service: CRUD operations for package records."""

from __future__ import annotations

from datetime import date

from nettunnel.domain.models import Package


class PackageService:
    """Manages package catalogue records in SQLite."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS packages (
                id TEXT PRIMARY KEY,
                provider_id TEXT NOT NULL,
                name TEXT NOT NULL,
                price REAL,
                currency TEXT DEFAULT 'LKR',
                quota REAL,
                quota_unit TEXT DEFAULT 'GB',
                validity TEXT,
                included_apps TEXT,
                fair_use_policy TEXT,
                terms_url TEXT,
                source_url TEXT,
                source_checked_at TEXT,
                notes TEXT,
                active INTEGER DEFAULT 1
            )
        """)
        conn.commit()
        conn.close()

    def create(self, package: Package) -> Package:
        import json
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO packages (
                    id, provider_id, name, price, currency, quota, quota_unit, validity,
                    included_apps, fair_use_policy, terms_url, source_url, source_checked_at,
                    notes, active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    package.id,
                    package.provider_id,
                    package.name,
                    package.price,
                    package.currency,
                    package.quota,
                    package.quota_unit,
                    package.validity,
                    json.dumps(package.included_apps),
                    package.fair_use_policy,
                    package.terms_url,
                    package.source_url,
                    package.source_checked_at.isoformat() if package.source_checked_at else None,
                    package.notes,
                    1 if package.active else 0,
                ),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"package id '{package.id}' already exists") from exc
        finally:
            conn.close()
        return package

    def get_all(self) -> list[Package]:
        import json
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT * FROM packages")
        rows = cur.fetchall()
        conn.close()
        return [
            Package(
                id=row[0],
                provider_id=row[1],
                name=row[2],
                price=row[3],
                currency=row[4] or "LKR",
                quota=row[5],
                quota_unit=row[6] or "GB",
                validity=row[7] or "",
                included_apps=json.loads(row[8]) if row[8] else [],
                fair_use_policy=row[9] or "",
                terms_url=row[10] or "",
                source_url=row[11] or "",
                source_checked_at=date.fromisoformat(row[12]) if row[12] else None,
                notes=row[13] or "",
                active=bool(row[14]),
            )
            for row in rows
        ]

    def get_by_provider(self, provider_id: str) -> list[Package]:
        import json
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT * FROM packages WHERE provider_id = ?", (provider_id,))
        rows = cur.fetchall()
        conn.close()
        return [
            Package(
                id=row[0],
                provider_id=row[1],
                name=row[2],
                price=row[3],
                currency=row[4] or "LKR",
                quota=row[5],
                quota_unit=row[6] or "GB",
                validity=row[7] or "",
                included_apps=json.loads(row[8]) if row[8] else [],
                fair_use_policy=row[9] or "",
                terms_url=row[10] or "",
                source_url=row[11] or "",
                source_checked_at=date.fromisoformat(row[12]) if row[12] else None,
                notes=row[13] or "",
                active=bool(row[14]),
            )
            for row in rows
        ]

    def get_by_id(self, package_id: str) -> Package | None:
        import json
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT * FROM packages WHERE id = ?", (package_id,))
        row = cur.fetchone()
        conn.close()
        if row is None:
            return None
        return Package(
            id=row[0],
            provider_id=row[1],
            name=row[2],
            price=row[3],
            currency=row[4] or "LKR",
            quota=row[5],
            quota_unit=row[6] or "GB",
            validity=row[7] or "",
            included_apps=json.loads(row[8]) if row[8] else [],
            fair_use_policy=row[9] or "",
            terms_url=row[10] or "",
            source_url=row[11] or "",
            source_checked_at=date.fromisoformat(row[12]) if row[12] else None,
            notes=row[13] or "",
            active=bool(row[14]),
        )

    def update(self, package: Package) -> Package:
        import json
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE packages
            SET provider_id = ?, name = ?, price = ?, currency = ?, quota = ?,
                quota_unit = ?, validity = ?, included_apps = ?, fair_use_policy = ?,
                terms_url = ?, source_url = ?, source_checked_at = ?, notes = ?, active = ?
            WHERE id = ?
            """,
            (
                package.provider_id,
                package.name,
                package.price,
                package.currency,
                package.quota,
                package.quota_unit,
                package.validity,
                json.dumps(package.included_apps),
                package.fair_use_policy,
                package.terms_url,
                package.source_url,
                package.source_checked_at.isoformat() if package.source_checked_at else None,
                package.notes,
                1 if package.active else 0,
                package.id,
            ),
        )
        conn.commit()
        conn.close()
        return package

    def delete(self, package_id: str) -> None:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("DELETE FROM packages WHERE id = ?", (package_id,))
        conn.commit()
        conn.close()
