"""Serve the rendered study, preserving the first-generation simulator at archive.html."""
from pathlib import Path
import sys

def build():
    return Path(__file__).with_name("driver.html").read_text()

if __name__=="__main__":
    dest=Path(sys.argv[1] if len(sys.argv)>1 else "../index.html")
    dest.write_text(build())
    dest.with_name("archive.html").write_text(Path(__file__).with_name("needle.html").read_text())
