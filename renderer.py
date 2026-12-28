"""
NULLSAINT // WATCHTOWER
THE ALL-SEEING
Renderer v0.2.0
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent

BG = "#09090B"
CRIMSON = "#DF4658"
RED = "#FF5266"
BONE = "#FFF1DC"
MUTED = "#E1D9C9"
GREEN = "#C4FFB0"
DIM = "#A13D48"

def render(
    signatures=34,
    tiers=5,
    online=True,
    mode="WIFI",
    preview=True,
    phase=0.0
):
    img = Image.new("RGB", (320, 256), BG)
    d = ImageDraw.Draw(img)

    def font(size, bold=False):
        name = (
            "DejaVuSansMono-Bold.ttf"
            if bold else "DejaVuSansMono.ttf"
        )
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            return ImageFont.load_default(size=size)

    def text(x, y, value, size=10,
             color=BONE, anchor="lt", bold=False):
        d.text(
            (x, y), str(value),
            font=font(size, bold),
            fill=color, anchor=anchor
        )

    # Subtle CRT scanlines
    for y in range(0, 256, 4):
        d.line((0, y, 320, y), fill="#101013")

    # Industrial corner brackets
    for x, y, dx, dy in [
        (8, 8, 1, 1),
        (311, 8, -1, 1),
        (8, 247, 1, -1),
        (311, 247, -1, -1)
    ]:
        d.line(
            [(x, y + 18*dy), (x, y),
             (x + 18*dx, y)],
            fill=CRIMSON, width=3
        )


    # Branding
    text(160, 7, "NULLSAINT",
         14, BONE, "mt", True)

    text(160, 23, "WATCHTOWER",
         30, BONE, "mt", True)

    d.line((12, 56, 308, 56),
           fill=CRIMSON, width=3)

    # Ritual geometry
    cx, cy = 160, 122

    for r in (60, 43):
        d.ellipse(
            (cx-r, cy-r, cx+r, cy+r),
            outline=DIM, width=3
        )

    for angle in range(0, 360, 12):
        d.arc(
            (cx-52, cy-52, cx+52, cy+52),
            angle+phase, angle+phase+5,
            fill=CRIMSON, width=3
        )

    for angle in range(0, 360, 30):
        a = math.radians(angle + phase)
        d.line(
            (
                cx+55*math.cos(a),
                cy+55*math.sin(a),
                cx+60*math.cos(a),
                cy+60*math.sin(a)
            ),
            fill=CRIMSON, width=3
        )

    # Triangle sigil
    d.line(
        [(160, 74), (208, 156),
         (112, 156), (160, 74)],
        fill=RED, width=3
    )

    # All-seeing eye
    eye = []

    for x in range(-32, 33):
        y = 17 * (1 - (x/32)**2)
        eye.append((cx+x, cy+6-y))

    for x in range(32, -33, -1):
        y = 17 * (1 - (x/32)**2)
        eye.append((cx+x, cy+6+y))

    d.polygon(eye, fill="#151014")
    d.line(eye + [eye[0]], fill=BONE, width=3)

    d.ellipse(
        (148, 116, 172, 140),
        outline=RED, width=3
    )

    pulse = 5 + 2 * math.sin(math.radians(phase * 2))
    d.ellipse(
        (160-pulse, 128-pulse, 160+pulse, 128+pulse),
        fill=BONE
    )


    # High-legibility telemetry
    text(12, 69, "SIGS", 16, BONE, bold=True)
    text(12, 88, f"{signatures:03}",
         32, BONE, bold=True)

    text(12, 129, "TIERS", 16, BONE, bold=True)
    text(12, 148, f"{tiers:02}",
         32, BONE, bold=True)

    text(308, 69, "LINK",
         16, BONE, "rt", True)

    text(308, 91,
         "ON" if online else "OFF",
         20, GREEN if online else RED,
         "rt", True)

    text(308, 129, "MODE",
         16, BONE, "rt", True)

    text(308, 151, mode,
         20, BONE, "rt", True)

    # Simplified status bar
    d.line((12, 190, 308, 190),
           fill=CRIMSON, width=3)

    status = "PREVIEW" if preview else (
        "SYSTEM ONLINE" if online else "SYSTEM OFFLINE"
    )

    text(160, 198, status,
         20, GREEN if online else RED,
         "mt", True)

    d.rectangle(
        (12, 226, 308, 245),
        fill="#702630"
    )

    text(160, 228, "ORDO AB CHAO",
         16, BONE, "mt", True)

    return img.resize(
        (160, 128),
        Image.Resampling.LANCZOS
    )

if __name__ == "__main__":
    output = ROOT / "output"
    output.mkdir(exist_ok=True)

    img = render()
    img.save(output / "watchtower.png")

    img.resize(
        (640, 512),
        Image.Resampling.NEAREST
    ).save(output / "watchtower_preview.png")

    print("NULLSAINT // WATCHTOWER")
    print("RENDERER: v0.2.0")
    print("THEME: THE ALL-SEEING")
    print("RESOLUTION: 160 x 128")
    print("RENDER COMPLETE")
