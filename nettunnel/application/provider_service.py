"""Provider service: CRUD operations for provider records."""

from __future__ import annotations

from datetime import date

from nettunnel.domain.models import Provider


class ProviderService:
    """Manages provider catalogue records in SQLite."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS providers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                country TEXT NOT NULL,
                website TEXT,
                support_url TEXT,
                notes TEXT,
                last_reviewed TEXT
            )
        """)
        conn.commit()
        conn.close()

    def create(self, provider: Provider) -> Provider:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO providers (id, name, country, website, support_url, notes, last_reviewed)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    provider.id,
                    provider.name,
                    provider.country,
                    provider.website,
                    provider.support_url,
                    provider.notes,
                    provider.last_reviewed.isoformat() if provider.last_reviewed else None,
                ),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"provider id '{provider.id}' already exists") from exc
        finally:
            conn.close()
        return provider

    def get_all(self) -> list[Provider]:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT id, name, country, website, support_url, notes, last_reviewed FROM providers")
        rows = cur.fetchall()
        conn.close()
        return [
            Provider(
                id=row[0],
                name=row[1],
                country=row[2],
                website=row[3] or "",
                support_url=row[4] or "",
                notes=row[5] or "",
                last_reviewed=date.fromisoformat(row[6]) if row[6] else None,
            )
            for row in rows
        ]

    def get_by_id(self, provider_id: str) -> Provider | None:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT id, name, country, website, support_url, notes, last_reviewed FROM providers WHERE id = ?", (provider_id,))
        row = cur.fetchone()
        conn.close()
        if row is None:
            return None
        return Provider(
            id=row[0],
            name=row[1],
            country=row[2],
            website=row[3] or "",
            support_url=row[4] or "",
            notes=row[5] or "",
            last_reviewed=date.fromisoformat(row[6]) if row[6] else None,
        )

    def update(self, provider: Provider) -> Provider:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE providers
            SET name = ?, country = ?, website = ?, support_url = ?, notes = ?, last_reviewed = ?
            WHERE id = ?
            """,
            (
                provider.name,
                provider.country,
                provider.website,
                provider.support_url,
                provider.notes,
                provider.last_reviewed.isoformat() if provider.last_reviewed else None,
                provider.id,
            ),
        )
        conn.commit()
        conn.close()
        return provider

    def delete(self, provider_id: str) -> None:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("DELETE FROM providers WHERE id = ?", (provider_id,))
        conn.commit()
        conn.close()
