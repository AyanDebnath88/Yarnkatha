"""One-off cleanup pass for the baby-wear photo batch (6 new products).

Auto-orient (EXIF), fractional crop to the product with a safe margin (no
clipping), autocontrast, then composite onto a solid dark mat matching the
site's --ink token at the same 4:5 aspect ratio the grid/detail pages display
at. The mat replaces the reflective glass-table background entirely so the
product pops instead of blending into the page's pale background, and since
the output AR already matches the display AR, object-cover never re-crops it.
Local Pillow only, no AI.
"""

import os
from PIL import Image, ImageOps

SRC_ROOT = r"E:\Claude Projects\Stitch & Twirl\new-products\_published"
DST_ROOT = r"E:\Claude Projects\Stitch & Twirl\public\products\baby"

CANVAS_W, CANVAS_H = 1600, 2000  # matches the site's aspect-[4/5] cards
MARGIN = 0.06  # product fits within the inner 88% of the canvas
MAT_COLOR = (42, 36, 32)  # --ink

# (source_file, dest_slug, dest_name, crop_box)
JOBS = [
    ("1.jpg", "cream-maroon-baby-dress", "hero.jpg", (0.0, 0.08, 1.0, 0.78)),
    ("4.jpg", "cream-maroon-baby-dress", "2.jpg", (0.0, 0.25, 1.0, 0.80)),

    ("2.jpg", "pink-green-baby-dress", "hero.jpg", (0.0, 0.18, 1.0, 0.62)),
    ("3.jpg", "pink-green-baby-dress", "2.jpg", (0.0, 0.06, 1.0, 0.88)),

    ("5.jpg", "striped-baby-romper", "hero.jpg", (0.05, 0.12, 0.95, 0.72)),

    ("6.jpg", "red-rose-appliques-set", "hero.jpg", (0.02, 0.0, 0.98, 1.0)),
    ("7.jpg", "red-rose-appliques-set", "2.jpg", (0.0, 0.0, 1.0, 1.0)),

    ("8.jpg", "cream-floral-baby-top", "hero.jpg", (0.02, 0.02, 0.98, 0.98)),
    ("9.jpg", "cream-floral-baby-top", "2.jpg", (0.0, 0.0, 1.0, 1.0)),

    ("10.jpg", "sunflower-baby-skirt", "hero.jpg", (0.0, 0.0, 1.0, 1.0)),
    ("11.jpg", "sunflower-baby-skirt", "2.jpg", (0.0, 0.0, 1.0, 1.0)),
]


def process(src_name, slug, name, box):
    src_path = os.path.join(SRC_ROOT, src_name)
    img = Image.open(src_path)
    img = ImageOps.exif_transpose(img)
    w, h = img.size
    l, t, r, b = box
    img = img.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    img = ImageOps.autocontrast(img, cutoff=1)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    inner_w, inner_h = CANVAS_W * (1 - 2 * MARGIN), CANVAS_H * (1 - 2 * MARGIN)
    scale = min(inner_w / img.width, inner_h / img.height)
    new_w, new_h = round(img.width * scale), round(img.height * scale)
    img = img.resize((new_w, new_h), Image.LANCZOS)

    canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), MAT_COLOR)
    canvas.paste(img, ((CANVAS_W - new_w) // 2, (CANVAS_H - new_h) // 2))

    dst_dir = os.path.join(DST_ROOT, slug)
    os.makedirs(dst_dir, exist_ok=True)
    dst_path = os.path.join(dst_dir, name)
    canvas.save(dst_path, "JPEG", quality=88)
    print(f"{src_name} -> products/baby/{slug}/{name}  ({canvas.width}x{canvas.height})")


for src_name, slug, name, box in JOBS:
    process(src_name, slug, name, box)

print("Done.")
