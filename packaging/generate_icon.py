"""Generate a CyberVault placeholder icon and pack it into a .icns file.

Produces:
  packaging/CyberVault.iconset/*.png
  packaging/CyberVault.icns

Design:
  - Rounded-rect dark navy background with subtle vertical gradient.
  - Gold keyhole silhouette.
  - "CV" wordmark in white below the keyhole.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ICONSET = HERE / "CyberVault.iconset"
ICNS = HERE / "CyberVault.icns"

# Apple-required sizes for .iconset
SIZES = [
    ("icon_16x16.png", 16),
    ("icon_16x16@2x.png", 32),
    ("icon_32x32.png", 32),
    ("icon_32x32@2x.png", 64),
    ("icon_128x128.png", 128),
    ("icon_128x128@2x.png", 256),
    ("icon_256x256.png", 256),
    ("icon_256x256@2x.png", 512),
    ("icon_512x512.png", 512),
    ("icon_512x512@2x.png", 1024),
]

NAVY_TOP = (32, 50, 90, 255)
NAVY_BOTTOM = (16, 24, 48, 255)
GOLD = (212, 164, 55, 255)
GOLD_HIGHLIGHT = (255, 210, 110, 255)
WHITE = (240, 240, 240, 255)


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _vertical_gradient(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), NAVY_BOTTOM)
    top = NAVY_TOP
    bottom = NAVY_BOTTOM
    for y in range(size):
        t = y / max(size - 1, 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        for x in range(size):
            img.putpixel((x, y), (r, g, b, 255))
    return img


def _rounded_mask(size: int, radius_ratio: float = 0.22) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    r = int(size * radius_ratio)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=r, fill=255)
    return mask


def _draw_keyhole(draw: ImageDraw.ImageDraw, size: int) -> None:
    cx = size / 2
    cy_circle = size * 0.42
    head_r = size * 0.13
    # head circle
    draw.ellipse(
        (cx - head_r, cy_circle - head_r, cx + head_r, cy_circle + head_r),
        fill=GOLD,
    )
    # stem (trapezoid)
    stem_top = cy_circle + head_r * 0.5
    stem_bottom = size * 0.70
    top_half = size * 0.035
    bot_half = size * 0.065
    draw.polygon(
        [
            (cx - top_half, stem_top),
            (cx + top_half, stem_top),
            (cx + bot_half, stem_bottom),
            (cx - bot_half, stem_bottom),
        ],
        fill=GOLD,
    )


def _draw_wordmark(img: Image.Image, size: int) -> None:
    draw = ImageDraw.Draw(img)
    text = "CV"
    font_size = max(12, int(size * 0.20))
    font = _font(font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (size - text_w) / 2 - bbox[0]
    y = size * 0.76 - text_h / 2 - bbox[1]
    draw.text((x, y), text, font=font, fill=WHITE)


def render(size: int) -> Image.Image:
    bg = _vertical_gradient(size)
    draw = ImageDraw.Draw(bg)
    _draw_keyhole(draw, size)
    if size >= 64:
        _draw_wordmark(bg, size)

    # round corners (transparent outside)
    rounded = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = _rounded_mask(size)
    rounded.paste(bg, (0, 0), mask=mask)
    return rounded


def main() -> int:
    if ICONSET.exists():
        shutil.rmtree(ICONSET)
    ICONSET.mkdir(parents=True)

    for name, size in SIZES:
        img = render(size)
        img.save(ICONSET / name, format="PNG")
        print(f"  wrote {name} ({size}px)")

    # Use macOS iconutil to combine into .icns
    if ICNS.exists():
        ICNS.unlink()
    result = subprocess.run(
        ["iconutil", "-c", "icns", str(ICONSET), "-o", str(ICNS)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print("iconutil failed:", result.stderr)
        return 1
    print(f"Created {ICNS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
