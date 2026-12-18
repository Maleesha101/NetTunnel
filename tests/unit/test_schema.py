"""Schema validation test for NetTunnel catalogue."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema


def _load_schema() -> dict:
    schema_path = Path(__file__).resolve().parent.parent.parent / "data" / "catalog.schema.json"
    with open(schema_path) as f:
        return json.load(f)


def test_schema_loaded():
    """Test that the schema file loads and has required fields."""
    schema = _load_schema()
    assert "properties" in schema
    assert "providers" in schema["properties"]
    assert "packages" in schema["properties"]
    assert schema["type"] == "object"


def test_catalogue_schema_valid():
    """Test that sample provider and package data conforms to the schema."""
    schema = _load_schema()

    sample_provider = {
        "id": "dialog",
        "name": "Dialog Axiata",
        "country": "LK",
        "website": "https://dialog.lk",
    }

    sample_package = {
        "id": "pkg-1",
        "provider_id": "dialog",
        "name": "Social Package",
        "price": 0,
        "currency": "LKR",
        "quota": 5,
        "quota_unit": "GB",
        "validity": "30 days",
        "included_apps": ["Facebook", "Instagram", "WhatsApp"],
        "fair_use_policy": "Fair use policy applies",
        "terms_url": "https://dialog.lk/terms",
        "source_url": "https://dialog.lk/packages",
        "source_checked_at": "2026-12-18",
        "notes": "Manually entered",
        "active": True,
    }

    doc = {"providers": [sample_provider], "packages": [sample_package]}

    jsonschema.validate(instance=doc, schema=schema)
