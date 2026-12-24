"""Build the needle-only presentation. All datasets are frozen, local releases."""
from pathlib import Path
import sys

def build():
    return Path(__file__).with_name("needle.html").read_text()

if __name__ == "__main__":
    Path(sys.argv[1] if len(sys.argv)>1 else "../index.html").write_text(build())
