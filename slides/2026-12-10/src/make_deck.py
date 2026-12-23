"""Build the short bilingual talk with only repository-local assets."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
def read(file):
    return (HERE / file).read_text().strip()


def build():
    inspect = read("inspect.html")
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<meta name="theme-color" content="#ffffff">
<title>Zero Gripper · One gripper, two jobs</title>
<style>{read('opening.css')}</style>
</head><body>
<main id="stage">
{read('opening.html')}
{inspect}
<nav aria-label="Slides">
<button id="prev" aria-label="Previous slide">←</button>
<div id="chapters"></div>
<button id="next-slide" aria-label="Next slide">→</button>
<button id="details"></button><a id="downloadFilm" download>↓ MP4</a><button id="lang">中文</button>
</nav>
</main>
<dialog id="methods"><button id="dismiss" aria-label="Close">×</button><div id="methodTable"></div></dialog>
<script>{read('opening.js')}</script>
<script type="module" src="assets/inspect.js?v=cloth2"></script>
</body></html>
"""


if __name__ == "__main__":
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "index.html"
    output.write_text(build())
    print("Wrote", output, "· 9 scenes and an interactive 3D replay")
