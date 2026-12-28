
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
override = os.environ.get("WATCHTOWER_MINITOO_ROOT")

candidates = (
    [Path(override).expanduser()] if override else [
        ROOT.parent / "NULLSAINT-MINITOO",
        ROOT.parent.parent / "NULLSAINT-MINITOO",
        Path.home() / "Projects/NULLSAINT-MINITOO"
    ]
)

for candidate in candidates:
    MINITOO_REFERENCE = candidate / "reference/minitoo/minitoo.py"
    if MINITOO_REFERENCE.is_file():
        MINITOO_REFERENCE = MINITOO_REFERENCE.resolve()
        break
else:
    raise FileNotFoundError("MiniToo reference repository unavailable")
