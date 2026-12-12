#!/usr/bin/env python3
"""Write the final donut recipe to entry.txt.

Stdlib only, deterministic, no network or external binaries.
Honours MAKEFUN_OUTPUT_DIR, else writes to /output.
"""
import os
import tempfile
from pathlib import Path

MAX_CHARS = 1000

# Final recipe, tightened from the draft: exact weights for every
# ingredient, a butter-in-stages knead, parchment-square proofing so
# rings keep their shape, a held oil-temperature band, and a glaze
# with a consistency cue a beginner can judge by eye.
RECIPE = """Vanilla-Lemon Donuts (12)
Dough: 420g bread flour, 50g sugar, 7g instant yeast, 5g salt, 1/4 tsp nutmeg, zest of 1 lemon, 180ml whole milk, 2 eggs (100g), 60g soft butter, 1 tsp vanilla.
Glaze: 200g icing sugar, 45ml milk, 1 tsp vanilla, 1g salt. Oil: 1.5L neutral.
1. Warm milk 40-43C, whisk in yeast + 1 tsp sugar, rest 5 min till foamy (no foam=new yeast).
2. Mix flour, remaining sugar, salt, nutmeg, zest. Add milk mix, eggs, vanilla; knead 5 min. Knead in butter 15g at a time, then 6-8 min till smooth, stretchy.
3. Cover, rise 60-75 min at 24C till doubled.
4. Roll to 12mm on floured bench. Cut 12x 8cm rounds, 3cm holes. On floured parchment, cover, proof 30-40 min till puffy; fingertip dent springs back slowly.
5. Heat oil to 175C. Fry 3 at a time, parchment down, peel paper after 10 sec, 60-75 sec/side till deep golden; hold oil 170-180C. Drain 2 min; holes 45 sec total.
6. Whisk glaze till it pours like honey. Dip warm tops, drip 10 sec, set 10 min. Crisp, pillowy; eat within 4h.
"""


def validate(text: str) -> None:
    """Fail loudly rather than emit an entry the gate would refuse."""
    if not text.strip():
        raise ValueError("recipe is empty")
    if len(text) > MAX_CHARS:
        raise ValueError(f"recipe is {len(text)} chars, limit {MAX_CHARS}")
    text.encode("utf-8")  # raises if not encodable
    for needle in ("420g", "175C", "Glaze:"):
        if needle not in text:
            raise ValueError(f"recipe is missing {needle!r}")


def write_atomically(target: Path, text: str) -> None:
    """Write via a temp file in the same directory, then rename."""
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def main() -> None:
    validate(RECIPE)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    target = out_dir / "entry.txt"
    write_atomically(target, RECIPE)
    # Read back and verify byte-for-byte, so a silent partial
    # write can never pass as a finished entry.
    written = target.read_text(encoding="utf-8")
    if written != RECIPE:
        raise RuntimeError("read-back mismatch after writing entry.txt")


if __name__ == "__main__":
    main()
