"""Regenerate catalog/products.xlsx from src/content/products/products.yaml.

Run this after adding a new product (or changing fields by hand in the
.yaml) so the spreadsheet mirror stays current. This OVERWRITES
catalog/products.xlsx — don't run it after editing the spreadsheet without
syncing first, or your spreadsheet edits will be lost; run sync_catalog.py
before this if you have unsynced spreadsheet changes.
"""
import os
import tempfile

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from PIL import Image as PILImage

from catalog_common import (
    CATALOG_XLSX,
    EDITABLE_FIELDS,
    READONLY_FIELDS,
    ROOT,
    category_from_hero_image,
    load_products,
)

THUMB_HEIGHT = 80  # px

COLUMNS = ["photo", "id"] + EDITABLE_FIELDS + READONLY_FIELDS
COLUMN_WIDTHS = {
    "photo": 13,
    "id": 26,
    "sku": 14,
    "title": 30,
    "tier": 12,
    "status": 10,
    "price": 9,
    "leadTime": 16,
    "materials": 28,
    "cardBlurb": 30,
    "description": 50,
    "seoTitle": 38,
    "seoDescription": 45,
    "careInstructions": 38,
    "category": 12,
    "publishedAt": 12,
}


def make_thumbnail(hero_image: str, tmp_dir: str):
    """Resize the product's hero image to a small JPEG for embedding; returns
    the temp file path, or None if the source image can't be found."""
    src = os.path.join(ROOT, "public", hero_image.lstrip("/"))
    if not os.path.isfile(src):
        return None
    img = PILImage.open(src).convert("RGB")
    w, h = img.size
    new_h = THUMB_HEIGHT
    new_w = int(w * new_h / h)
    img = img.resize((new_w, new_h), PILImage.LANCZOS)
    out_path = os.path.join(tmp_dir, os.path.basename(hero_image).replace(".jpg", "") + "_thumb.jpg")
    img.save(out_path, "JPEG", quality=80)
    return out_path


def main():
    products = load_products()
    photo_col_index = COLUMNS.index("photo") + 1

    wb = Workbook()
    ws = wb.active
    ws.title = "Products"

    ws.append(COLUMNS)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "A2"

    with tempfile.TemporaryDirectory() as tmp_dir:
        for row_idx, p in enumerate(sorted(products, key=lambda e: e["id"]), start=2):
            row = []
            for col in COLUMNS:
                if col == "photo":
                    row.append("")  # image is anchored as an overlay, not a cell value
                elif col == "category":
                    row.append(category_from_hero_image(p.get("heroImage", "")))
                elif col == "publishedAt":
                    row.append(str(p.get("publishedAt", "")))
                else:
                    row.append(p.get(col, ""))
            ws.append(row)
            ws.row_dimensions[row_idx].height = THUMB_HEIGHT * 0.75  # points ≈ px * 0.75

            thumb_path = make_thumbnail(p.get("heroImage", ""), tmp_dir)
            if thumb_path:
                xl_img = XLImage(thumb_path)
                ws.add_image(xl_img, f"{get_column_letter(photo_col_index)}{row_idx}")

        wrap_cols = {"description", "seoDescription", "cardBlurb"}
        for i, col in enumerate(COLUMNS, start=1):
            ws.column_dimensions[get_column_letter(i)].width = COLUMN_WIDTHS.get(col, 16)
            if col in wrap_cols:
                for row_idx in range(2, len(products) + 2):
                    ws.cell(row=row_idx, column=i).alignment = Alignment(wrap_text=True, vertical="top")

        os.makedirs(os.path.dirname(CATALOG_XLSX), exist_ok=True)
        wb.save(CATALOG_XLSX)
    print(f"Wrote {len(products)} products to {CATALOG_XLSX}")


if __name__ == "__main__":
    main()
