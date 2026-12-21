"""Backup and restore service for the catalogue."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from nettunnel.domain.models import Package, Provider


class BackupService:
    """Exports and restores provider/package catalogue data."""

    def __init__(self, provider_service, package_service) -> None:
        self._provider_service = provider_service
        self._package_service = package_service

    def export_backup(self) -> str:
        """Export all providers and packages as a JSON string."""
        providers = self._provider_service.get_all()
        packages = self._package_service.get_all()

        data = {
            "version": 1,
            "providers": [
                {
                    "id": p.id,
                    "name": p.name,
                    "country": p.country,
                    "website": p.website,
                    "support_url": p.support_url,
                    "notes": p.notes,
                    "last_reviewed": p.last_reviewed.isoformat() if p.last_reviewed else None,
                }
                for p in providers
            ],
            "packages": [
                {
                    "id": p.id,
                    "provider_id": p.provider_id,
                    "name": p.name,
                    "price": p.price,
                    "currency": p.currency,
                    "quota": p.quota,
                    "quota_unit": p.quota_unit,
                    "validity": p.validity,
                    "included_apps": p.included_apps,
                    "fair_use_policy": p.fair_use_policy,
                    "terms_url": p.terms_url,
                    "source_url": p.source_url,
                    "source_checked_at": p.source_checked_at.isoformat() if p.source_checked_at else None,
                    "notes": p.notes,
                    "active": p.active,
                }
                for p in packages
            ],
        }
        return json.dumps(data, indent=2)

    def restore_backup(self, data: str) -> int:
        """Restore provider/package data from a JSON backup string.

        Returns the number of records restored.
        """
        parsed: Any = json.loads(data)
        if not isinstance(parsed, dict) or "providers" not in parsed or "packages" not in parsed:
            raise ValueError("backup must contain 'providers' and 'packages' arrays")

        restored = 0

        # Remove existing records first (restore overwrites).
        for provider in self._provider_service.get_all():
            self._provider_service.delete(provider.id)
        for package in self._package_service.get_all():
            self._package_service.delete(package.id)

        # Restore providers
        for p in parsed["providers"]:
            provider = Provider(
                id=p["id"],
                name=p["name"],
                country=p["country"],
                website=p.get("website", ""),
                support_url=p.get("support_url", ""),
                notes=p.get("notes", ""),
                last_reviewed=p.get("last_reviewed"),
            )
            self._provider_service.create(provider)
            restored += 1

        # Restore packages
        for p in parsed["packages"]:
            package = Package(
                id=p["id"],
                provider_id=p["provider_id"],
                name=p["name"],
                price=p.get("price"),
                currency=p.get("currency", "LKR"),
                quota=p.get("quota"),
                quota_unit=p.get("quota_unit", "GB"),
                validity=p.get("validity", ""),
                included_apps=p.get("included_apps", []),
                fair_use_policy=p.get("fair_use_policy", ""),
                terms_url=p.get("terms_url", ""),
                source_url=p.get("source_url", ""),
                source_checked_at=p.get("source_checked_at"),
                notes=p.get("notes", ""),
                active=p.get("active", True),
            )
            self._package_service.create(package)
            restored += 1

        return restored
