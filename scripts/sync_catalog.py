"""Sync edits made in catalog/products.xlsx back into products.yaml.

This is the "CRM" half: edit price/description/status/etc in the
spreadsheet, run this script, and the site's catalog updates. Only fields
in EDITABLE_FIELDS are touched; images, heroImage, and other structural
fields are left exactly as they are in products.yaml.

- A spreadsheet row whose id isn't in products.yaml is skipped (new
  products need an image folder set up via the normal photo pipeline
  first — add the yaml entry, run export_catalog.py, then edit prices in
  the spreadsheet).
- A products.yaml id missing from the spreadsheet is left untouched (a
  spreadsheet edit never deletes a live listing).
"""
from openpyxl import load_workbook

from catalog_common import CATALOG_XLSX, EDITABLE_FIELDS, load_products, write_products

NUMERIC_FIELDS = {"price"}


def main():
    wb = load_workbook(CATALOG_XLSX)
    ws = wb.active
    header = [cell.value for cell in ws[1]]

    rows_by_id = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        record = dict(zip(header, row))
        pid = record.get("id")
        if pid:
            rows_by_id[pid] = record

    products = load_products()
    products_by_id = {p["id"]: p for p in products}

    changes = []
    for pid, row in rows_by_id.items():
        if pid not in products_by_id:
            print(f"SKIP: '{pid}' is in the spreadsheet but not in products.yaml — "
                  f"add it via the photo pipeline first, then export_catalog.py.")
            continue
        entry = products_by_id[pid]
        for field in EDITABLE_FIELDS:
            new_value = row.get(field)
            if new_value is None or new_value == "":
                continue
            if field in NUMERIC_FIELDS:
                new_value = int(new_value) if float(new_value).is_integer() else float(new_value)
            old_value = entry.get(field)
            if str(old_value) != str(new_value):
                changes.append((pid, field, old_value, new_value))
                entry[field] = new_value

    missing = set(products_by_id) - set(rows_by_id)
    for pid in sorted(missing):
        print(f"NOTE: '{pid}' exists in products.yaml but has no spreadsheet row — left untouched.")

    if not changes:
        print("No changes found — products.yaml already matches the spreadsheet.")
        return

    write_products(products)
    print(f"\nApplied {len(changes)} change(s):")
    for pid, field, old, new in changes:
        print(f"  {pid}: {field}  {old!r} -> {new!r}")
    print("\nproducts.yaml updated. Review the diff, then commit and push.")


if __name__ == "__main__":
    main()
