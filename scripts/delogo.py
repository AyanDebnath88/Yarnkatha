"""Remove the small sparkle watermark Flow (Google's image tool) stamps in
the bottom-right corner of generated/edited product photos.

Patches the watermark region with a horizontally-mirrored copy of the
opposite corner (same background, no watermark), feathered at the edges so
there's no visible seam. Works for flat gradients and textured surfaces
(wood grain, linen, jute) alike, since it reuses real texture from the same
photo rather than blurring.

Usage: python delogo.py <input> <output> [--box x0,y0,x1,y1]
Box is fractional (0-1) image coordinates of the watermark's bounding box;
defaults to where Flow places it.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

DEFAULT_BOX = (0.74, 0.80, 0.94, 0.95)


def delogo(path, out_path, box=DEFAULT_BOX, target_size=None):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = (int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3]))
    bw, bh = x1 - x0, y1 - y0

    mx1 = w - x0
    mx0 = mx1 - bw
    patch = im.crop((mx0, y0, mx1, y1)).transpose(Image.FLIP_LEFT_RIGHT)

    yy, xx = np.mgrid[0:bh, 0:bw]
    cx, cy = bw / 2, bh / 2
    d = np.sqrt(((xx - cx) / (bw / 2)) ** 2 + ((yy - cy) / (bh / 2)) ** 2)
    alpha = np.where(d < 0.7, 255, np.clip(255 * (1 - (d - 0.7) / 0.3), 0, 255)).astype(np.uint8)
    mask = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(radius=bw * 0.08))

    im.paste(patch, (x0, y0), mask)
    if target_size:
        im = im.resize(target_size, Image.LANCZOS)
    im.save(out_path, "JPEG", quality=92)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    delogo(src, dst)
    print(f"Wrote {dst}")
