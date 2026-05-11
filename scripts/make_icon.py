"""Generate assets/whisper.ico from the tray glyph."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "whisper.ico"
OUT.parent.mkdir(parents=True, exist_ok=True)


def render(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size
    # Triangle arrondi noir (rounded corners via filled polygon + thick outline)
    cx, cy = s / 2, s * 0.56
    half = s * 0.40
    pts = [
        (cx, cy - half),
        (cx + half * 0.92, cy + half * 0.55),
        (cx - half * 0.92, cy + half * 0.55),
    ]
    # Polygon body + thick rounded outline (= "rounded triangle")
    line_w = max(1, int(s * 0.12))
    d.polygon(pts, fill=(15, 15, 18, 255))
    # Outline rounded by drawing thick lines + circles at vertices
    for i in range(3):
        a = pts[i]
        b = pts[(i + 1) % 3]
        d.line([a, b], fill=(15, 15, 18, 255), width=line_w)
    for px, py in pts:
        r = line_w / 2
        d.ellipse([px - r, py - r, px + r, py + r], fill=(15, 15, 18, 255))

    # Demi-lune blanche en bas
    moon_w = s * 0.34
    moon_h = s * 0.20
    mx = cx - moon_w / 2
    my = cy + s * 0.05
    d.chord([mx, my, mx + moon_w, my + moon_h * 2], 0, 180,
            fill=(255, 255, 255, 255))
    return img


sizes = [16, 24, 32, 48, 64, 128, 256]
imgs = [render(s) for s in sizes]
imgs[-1].save(OUT, format="ICO", sizes=[(s, s) for s in sizes])
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
