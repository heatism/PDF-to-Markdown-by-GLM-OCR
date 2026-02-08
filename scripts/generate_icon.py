#!/usr/bin/env python3
"""Generate a placeholder app icon for PDF to Markdown Converter.

Creates a 1024x1024 PNG icon with a document shape and "PDF->MD" text.
Requires: Pillow
"""

import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("ERROR: Pillow is required to generate icons.")
    print("Install it with: pip3 install Pillow")
    sys.exit(1)


def generate_icon(output_path: Path) -> None:
    """Generate a 1024x1024 app icon PNG.

    Args:
        output_path: Where to save the PNG file.
    """
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background rounded rectangle
    margin = 80
    radius = 180
    draw.rounded_rectangle(
        [margin, margin, size - margin, size - margin],
        radius=radius,
        fill=(41, 98, 255),
    )

    # Document shape (white, with folded corner)
    doc_left = 280
    doc_top = 180
    doc_right = 744
    doc_bottom = 700
    fold_size = 100

    # Document body
    doc_points = [
        (doc_left, doc_top),
        (doc_right - fold_size, doc_top),
        (doc_right, doc_top + fold_size),
        (doc_right, doc_bottom),
        (doc_left, doc_bottom),
    ]
    draw.polygon(doc_points, fill=(255, 255, 255))

    # Folded corner
    fold_points = [
        (doc_right - fold_size, doc_top),
        (doc_right, doc_top + fold_size),
        (doc_right - fold_size, doc_top + fold_size),
    ]
    draw.polygon(fold_points, fill=(200, 210, 240))

    # "PDF" text lines (simulate text lines on document)
    line_y = doc_top + 140
    for width_ratio in [0.7, 0.5, 0.6, 0.4]:
        line_width = int((doc_right - doc_left - 80) * width_ratio)
        draw.rounded_rectangle(
            [doc_left + 40, line_y, doc_left + 40 + line_width, line_y + 18],
            radius=4,
            fill=(180, 195, 230),
        )
        line_y += 40

    # Arrow symbol
    arrow_y = 720
    arrow_cx = size // 2
    # Arrow body
    draw.rounded_rectangle(
        [arrow_cx - 80, arrow_y, arrow_cx + 80, arrow_y + 24],
        radius=6,
        fill=(255, 255, 255),
    )
    # Arrowhead
    draw.polygon(
        [
            (arrow_cx + 60, arrow_y - 20),
            (arrow_cx + 120, arrow_y + 12),
            (arrow_cx + 60, arrow_y + 44),
        ],
        fill=(255, 255, 255),
    )

    # "PDF" label at top-left
    try:
        font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100)
        font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 80)
    except OSError:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    draw.text(
        (200, 790), "PDF", fill=(255, 255, 255), font=font_large, anchor="lm"
    )
    draw.text(
        (size // 2, 790), "->", fill=(200, 220, 255), font=font_small, anchor="mm"
    )
    draw.text(
        (size - 200, 790), "MD", fill=(255, 255, 255), font=font_large, anchor="rm"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), "PNG")
    print(f"Icon saved to {output_path}")


if __name__ == "__main__":
    default_output = Path(__file__).parent.parent / "assets" / "icon_base.png"
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else default_output
    generate_icon(out)
