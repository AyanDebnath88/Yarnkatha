"""One-off cleanup pass for the baby-wear photo batch (6 new products).

Same approach as cleanup-photos.py: auto-orient (EXIF), mild autocontrast,
fractional crop to trim table/background clutter at the edges, resize,
save as JPEG into public/products/baby/<slug>/. Local Pillow only, no AI.
"""

import os
from PIL import Image, ImageOps

SRC_ROOT = r"E:\Claude Projects\Stitch & Twirl\new-products\baby-batch"
DST_ROOT = r"E:\Claude Projects\Stitch & Twirl\public\products\baby"
MAX_WIDTH = 1600

# (source_file, dest_slug, dest_name, crop_box)
JOBS = [
    ("1.jpg", "cream-maroon-frock", "hero.jpg", (0.05, 0.05, 0.95, 0.85)),
    ("4.jpg", "cream-maroon-frock", "2.jpg", (0.05, 0.05, 0.95, 0.85)),

    ("2.jpg", "pink-green-frock", "hero.jpg", (0.05, 0.25, 0.95, 0.95)),
    ("3.jpg", "pink-green-frock", "2.jpg", (0.02, 0.05, 0.98, 0.85)),

    ("5.jpg", "striped-mini-romper", "hero.jpg", (0.1, 0.1, 0.9, 0.95)),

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
    if img.width > MAX_WIDTH:
        new_h = int(img.height * MAX_WIDTH / img.width)
        img = img.resize((MAX_WIDTH, new_h), Image.LANCZOS)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    dst_dir = os.path.join(DST_ROOT, slug)
    os.makedirs(dst_dir, exist_ok=True)
    dst_path = os.path.join(dst_dir, name)
    img.save(dst_path, "JPEG", quality=88)
    print(f"{src_name} -> products/baby/{slug}/{name}  ({img.width}x{img.height})")


for src_name, slug, name, box in JOBS:
    process(src_name, slug, name, box)

print("Done.")
