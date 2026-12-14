"""Regenerate catalog/products.xlsx from src/content/products/products.yaml.

Run this after adding a new product (or changing fields by hand in the
.yaml) so the spreadsheet mirror stays current. This OVERWRITES
catalog/products.xlsx — don't run it after editing the spreadsheet without
syncing first, or your spreadsheet edits will be lost; run sync_catalog.py
before this if you have unsynced spreadsheet changes.
"""
import datetime
import os
import tempfile

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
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

THUMB_SIZE = 72  # px, square

COLUMNS = ["photo", "id"] + EDITABLE_FIELDS + READONLY_FIELDS
STRUCTURAL_COLUMNS = {"id", "category", "publishedAt"}  # not synced back by sync_catalog.py
PHOTO_COLUMN = "photo"
COLUMN_WIDTHS = {
    "photo": 11,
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

FONT_NAME = "Arial"
HEADER_FILL = PatternFill("solid", fgColor="9C3511")  # matches site's --clay accent
STRUCTURAL_FILL = PatternFill("solid", fgColor="EDEAE5")  # muted — read-only / don't edit
PHOTO_FILL = PatternFill("solid", fgColor="2A2420")  # site's --ink — dark backdrop so light product photos don't blend into a pale cell
BAND_FILL = PatternFill("solid", fgColor="F7F4EF")  # faint row banding
STATUS_FILLS = {
    "available": (PatternFill("solid", fgColor="DCEEDC"), "1E5E20"),
    "sold": (PatternFill("solid", fgColor="E8E6E3"), "6B6560"),
}
THIN_GREY = Side(style="thin", color="D9D4CC")
CELL_BORDER = Border(left=THIN_GREY, right=THIN_GREY, top=THIN_GREY, bottom=THIN_GREY)


def make_thumbnail(hero_image: str, tmp_dir: str):
    """Center-crop the product's hero image to a fixed square JPEG for
    embedding, so every thumbnail is identical in footprint regardless of
    the source photo's aspect ratio (a variable-width thumbnail is what was
    causing images to visually overlap into the next column). Returns the
    temp file path, or None if the source image can't be found."""
    src = os.path.join(ROOT, "public", hero_image.lstrip("/"))
    if not os.path.isfile(src):
        return None
    img = PILImage.open(src).convert("RGB")
    w, h = img.size
    side = min(w, h)
    left, top = (w - side) // 2, (h - side) // 2
    img = img.crop((left, top, left + side, top + side)).resize((THUMB_SIZE, THUMB_SIZE), PILImage.LANCZOS)
    out_path = os.path.join(tmp_dir, os.path.basename(hero_image).replace(".jpg", "") + "_thumb.jpg")
    img.save(out_path, "JPEG", quality=85)
    return out_path


def main():
    products = load_products()
    photo_col_index = COLUMNS.index("photo") + 1
    last_col_letter = get_column_letter(len(COLUMNS))

    wb = Workbook()
    ws = wb.active
    ws.title = "Products"

    ws.append(COLUMNS)
    for cell in ws[1]:
        cell.font = Font(name=FONT_NAME, bold=True, color="FFFFFF", size=11)
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(vertical="center")
        cell.border = CELL_BORDER
    ws.row_dimensions[1].height = 22
    # Freeze the header row and the photo/id/sku columns, so scrolling right
    # to the long description/SEO columns never loses track of which row
    # (and which SKU) you're looking at.
    ws.freeze_panes = "D2"

    with tempfile.TemporaryDirectory() as tmp_dir:
        for row_idx, p in enumerate(sorted(products, key=lambda e: e["id"]), start=2):
            row = []
            published = p.get("publishedAt")
            for col in COLUMNS:
                if col == "photo":
                    row.append("")  # image is anchored as an overlay, not a cell value
                elif col == "category":
                    row.append(category_from_hero_image(p.get("heroImage", "")))
                elif col == "publishedAt":
                    try:
                        row.append(datetime.date.fromisoformat(str(published)))
                    except (TypeError, ValueError):
                        row.append(str(published or ""))
                else:
                    row.append(p.get(col, ""))
            ws.append(row)
            ws.row_dimensions[row_idx].height = 56

            band = BAND_FILL if row_idx % 2 == 0 else PatternFill(fill_type=None)
            for i, col in enumerate(COLUMNS, start=1):
                cell = ws.cell(row=row_idx, column=i)
                cell.font = Font(name=FONT_NAME, size=10)
                cell.border = CELL_BORDER
                cell.alignment = Alignment(vertical="center", wrap_text=False)
                if col == PHOTO_COLUMN:
                    cell.fill = PHOTO_FILL
                elif col in STRUCTURAL_COLUMNS:
                    cell.fill = STRUCTURAL_FILL
                    cell.font = Font(name=FONT_NAME, size=10, italic=True, color="6B6560")
                else:
                    cell.fill = band

            status_cell = ws.cell(row=row_idx, column=COLUMNS.index("status") + 1)
            fill, color = STATUS_FILLS.get(p.get("status"), (None, None))
            if fill:
                status_cell.fill = fill
                status_cell.font = Font(name=FONT_NAME, size=10, bold=True, color=color)

            price_cell = ws.cell(row=row_idx, column=COLUMNS.index("price") + 1)
            price_cell.number_format = '"₹"#,##0'

            published_cell = ws.cell(row=row_idx, column=COLUMNS.index("publishedAt") + 1)
            if isinstance(published_cell.value, datetime.date):
                published_cell.number_format = "yyyy-mm-dd"

            thumb_path = make_thumbnail(p.get("heroImage", ""), tmp_dir)
            if thumb_path:
                xl_img = XLImage(thumb_path)
                ws.add_image(xl_img, f"{get_column_letter(photo_col_index)}{row_idx}")

        for i, col in enumerate(COLUMNS, start=1):
            ws.column_dimensions[get_column_letter(i)].width = COLUMN_WIDTHS.get(col, 16)

        last_row = len(products) + 1
        ws.auto_filter.ref = f"A1:{last_col_letter}{last_row}"

        os.makedirs(os.path.dirname(CATALOG_XLSX), exist_ok=True)
        wb.save(CATALOG_XLSX)
    print(f"Wrote {len(products)} products to {CATALOG_XLSX}")


if __name__ == "__main__":
    main()
