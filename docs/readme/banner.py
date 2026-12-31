# /// script
# requires-python = ">=3.12"
# dependencies = ["figurekit @ git+https://github.com/BenBotsch/FigureKit@d3040f8"]
# ///
"""Draw the README banner in a light and a dark version, in the style of FigureKit.

Run from the repository root:

    uv run docs/readme/banner.py
"""

from functools import partial
from pathlib import Path

import figkit

STEPS = (
    ("Case", "facts with\ntheir origin"),
    ("Snapshot", "unchanged\nlaw copies"),
    ("Rule", "transitional\nprovisions"),
    ("Version", "valid on the\nrelevant day"),
    ("Answer", "one version\nor a reason"),
)


if __name__ == "__main__":
    figkit.render(
        Path(__file__).parent,
        "banner",
        partial(figkit.step_banner, STEPS),
        outputs=(figkit.SVG,),
    )
