"""Render the read-only dashboard; private roots are supplied locally."""
from pathlib import Path
from html_dashboard import render_html
import os
import sys
root = Path(os.environ.get("CT_EXPERIMENT_ROOT", str(Path(__file__).resolve().parent / "private-experiment")))
sys.stdout.buffer.write(render_html(root).encode("utf-8"))
