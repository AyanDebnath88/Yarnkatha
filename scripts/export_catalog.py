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

from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from PIL import Image as PILImage

from catalog_common import (
    CATALOG_XLSX,
    EDITABLE_FIELDS,
    READONLY_FIELDS,
    ROOT,
    category_from_hero_image,
    load_products,
)

SITE_URL = "https://yarnkatha.com"
THUMB_SIZE = 72  # px, square

# CRM-only columns: never touched by sync_catalog.py (not in EDITABLE_FIELDS),
# so they live only in the spreadsheet. imageUrl is recomputed fresh every
# run; mfgPrice is a manual cost input preserved across reruns (read back
# from the previous workbook before it's overwritten, since products.yaml
# has nowhere to hold it); margin/marginPct are formulas derived from it.
CRM_ONLY_COLUMNS = ["imageUrl", "mfgPrice", "margin", "marginPct"]

COLUMNS = ["photo", "id", "imageUrl"] + EDITABLE_FIELDS[:5] + ["mfgPrice", "margin", "marginPct"] + EDITABLE_FIELDS[5:] + READONLY_FIELDS
STRUCTURAL_COLUMNS = {"id", "imageUrl", "margin", "marginPct", "category", "publishedAt"}  # not synced back by sync_catalog.py
PHOTO_COLUMN = "photo"
DROPDOWN_COLUMNS = {
    "tier": ["signature", "quick-ship"],
    "status": ["available", "sold"],
}
COLUMN_WIDTHS = {
    "photo": 11,
    "id": 26,
    "imageUrl": 30,
    "sku": 14,
    "title": 30,
    "tier": 12,
    "status": 10,
    "price": 9,
    "mfgPrice": 10,
    "margin": 10,
    "marginPct": 11,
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


def load_previous_mfg_prices():
    """Reads the mfgPrice column (id -> value) from the existing workbook
    before it's overwritten, so hand-entered cost prices survive a re-export.
    Returns {} if there's no previous file or no mfgPrice column yet."""
    if not os.path.isfile(CATALOG_XLSX):
        return {}
    try:
        wb = load_workbook(CATALOG_XLSX, data_only=True)
        ws = wb.active
        header = [cell.value for cell in ws[1]]
        if "id" not in header or "mfgPrice" not in header:
            return {}
        id_idx, mfg_idx = header.index("id"), header.index("mfgPrice")
        prices = {}
        for row in ws.iter_rows(min_row=2, values_only=True):
            pid, mfg = row[id_idx], row[mfg_idx]
            if pid and isinstance(mfg, (int, float)):
                prices[pid] = mfg
        return prices
    except Exception:
        return {}


def main():
    products = load_products()
    prev_mfg_prices = load_previous_mfg_prices()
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
                elif col == "imageUrl":
                    row.append(SITE_URL + p.get("heroImage", ""))
                elif col == "mfgPrice":
                    row.append(prev_mfg_prices.get(p["id"], ""))
                elif col in ("margin", "marginPct"):
                    row.append("")  # filled in as a formula below, once the row exists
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

            # mfgPrice is the one manual input in this block (blue, per the
            # financial-model convention) — margin/marginPct are formulas
            # derived from it and price, so they recalc if either changes.
            price_letter = get_column_letter(COLUMNS.index("price") + 1)
            mfg_letter = get_column_letter(COLUMNS.index("mfgPrice") + 1)
            mfg_cell = ws.cell(row=row_idx, column=COLUMNS.index("mfgPrice") + 1)
            mfg_cell.font = Font(name=FONT_NAME, size=10, color="0000FF")
            mfg_cell.number_format = '"₹"#,##0'

            margin_cell = ws.cell(row=row_idx, column=COLUMNS.index("margin") + 1)
            margin_cell.value = f'=IF({mfg_letter}{row_idx}="","",{price_letter}{row_idx}-{mfg_letter}{row_idx})'
            margin_cell.number_format = '"₹"#,##0;("₹"#,##0)'

            margin_pct_cell = ws.cell(row=row_idx, column=COLUMNS.index("marginPct") + 1)
            margin_pct_cell.value = (
                f'=IF(OR({mfg_letter}{row_idx}="",{price_letter}{row_idx}=0),"",'
                f'({price_letter}{row_idx}-{mfg_letter}{row_idx})/{price_letter}{row_idx})'
            )
            margin_pct_cell.number_format = "0.0%"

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

        # Dropdowns for the enum fields, with headroom for rows added by
        # hand before the next export (new products still need the photo
        # pipeline first, but this keeps tier/status valid in the meantime).
        validation_last_row = last_row + 20
        for col, choices in DROPDOWN_COLUMNS.items():
            col_letter = get_column_letter(COLUMNS.index(col) + 1)
            dv = DataValidation(
                type="list",
                formula1='"' + ",".join(choices) + '"',
                allow_blank=True,
                showDropDown=False,  # openpyxl quirk: False is what actually shows the arrow
            )
            ws.add_data_validation(dv)
            dv.add(f"{col_letter}2:{col_letter}{validation_last_row}")

        os.makedirs(os.path.dirname(CATALOG_XLSX), exist_ok=True)
        wb.save(CATALOG_XLSX)
    print(f"Wrote {len(products)} products to {CATALOG_XLSX}")


if __name__ == "__main__":
    main()
