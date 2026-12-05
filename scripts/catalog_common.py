"""Shared helpers for the products.yaml <-> catalog/products.xlsx CRM sync.

Field ordering below mirrors src/content.config.ts exactly. If you add a
field to the schema, add it here too (both EDITABLE_FIELDS if it should be
spreadsheet-editable, and SCHEMA_ORDER so the YAML writer places it correctly).
"""
import datetime
import os

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS_YAML = os.path.join(ROOT, "src", "content", "products", "products.yaml")
CATALOG_XLSX = os.path.join(ROOT, "catalog", "products.xlsx")

# Fields the spreadsheet can edit and sync back into products.yaml.
EDITABLE_FIELDS = [
    "sku",
    "title",
    "tier",
    "status",
    "price",
    "leadTime",
    "materials",
    "cardBlurb",
    "description",
    "seoTitle",
    "seoDescription",
    "careInstructions",
]

# Structural fields the spreadsheet shows for reference but never writes back
# (owned by the photo pipeline / content.config.ts, not the CRM).
READONLY_FIELDS = ["category", "publishedAt"]

# Full write order for products.yaml, matching content.config.ts.
SCHEMA_ORDER = [
    "id",
    "title",
    "sku",
    "tier",
    "price",
    "status",
    "leadTime",
    "materials",
    "hoursToMake",
    "heroImage",
    "images",
    "description",
    "cardBlurb",
    "seoTitle",
    "seoDescription",
    "sizeGuide",
    "careInstructions",
    "paymentLinkUrl",
    "whatsappMessage",
    "publishedAt",
]


def load_products():
    """Returns list of product dicts, in file order."""
    with open(PRODUCTS_YAML, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data or []


def category_from_hero_image(hero_image: str) -> str:
    parts = hero_image.strip("/").split("/")
    # /products/<category>/<slug>/hero.jpg
    return parts[1] if len(parts) > 1 and parts[0] == "products" else ""


def _yaml_scalar(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    text = str(value)
    # Quote unless it's a bare word/number-safe id-like string already used unquoted (ids only).
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def serialize_entry(entry: dict) -> str:
    lines = []
    for key in SCHEMA_ORDER:
        if key not in entry or entry[key] is None:
            continue
        value = entry[key]
        if key == "id":
            lines.append(f"- id: {value}")
        elif key == "images":
            lines.append("  images:")
            for img in value:
                lines.append(f'    - "{img}"')
        elif key == "description":
            lines.append("  description: |")
            for line in str(value).rstrip("\n").split("\n"):
                lines.append(f"    {line}".rstrip())
        else:
            lines.append(f"  {key}: {_yaml_scalar(value)}")
    return "\n".join(lines)


def write_products(entries: list):
    header = (
        "# All products live in this one file instead of one .md per product —\n"
        "# keeps the catalog scannable as it grows. Add a new product by appending\n"
        "# an entry here; see content.config.ts for the schema each entry must match.\n"
        "#\n"
        "# Price/description/status edits: use catalog/products.xlsx and\n"
        "# `python scripts/sync_catalog.py` instead of hand-editing this file where\n"
        "# possible — see README for the CRM workflow.\n"
    )
    body = "\n\n".join(serialize_entry(e) for e in entries)
    with open(PRODUCTS_YAML, "w", encoding="utf-8", newline="\n") as f:
        f.write(header + "\n" + body + "\n")
