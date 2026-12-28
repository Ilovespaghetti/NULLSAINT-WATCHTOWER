"""
NULLSAINT // WATCHTOWER
THE LIVING SIGIL
Animation engine v0.4.0
"""

from pathlib import Path
from renderer import render

ROOT = Path(__file__).resolve().parent

def animate(
    signatures=34,
    tiers=5,
    online=True,
    mode="WIFI",
    frame_count=24,
    duration=150,
    preview=True
):
    frames = []

    for i in range(frame_count):
        phase = 360 * i / frame_count

        frame = render(
            signatures=signatures,
            tiers=tiers,
            online=online,
            mode=mode,
            preview=preview,
            phase=phase if online else 0
        )

        frames.append(frame)

    output = ROOT / "output/watchtower_animated.gif"
    output.parent.mkdir(exist_ok=True)

    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        disposal=2,
        optimize=True
    )

    print("NULLSAINT // THE LIVING SIGIL")
    print(f"FRAMES: {frame_count}")
    print(f"FRAME DURATION: {duration} ms")
    print(f"LOOP: {frame_count * duration / 1000}s")
    print(f"SIZE: {output.stat().st_size} bytes")
    print(f"OUTPUT: {output}")

    return output

if __name__ == "__main__":
    animate()
