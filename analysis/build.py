"""Rebuild the dashboard (index.html) from the data in ../data."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import dash, p_nhs

spec = p_nhs.nhs()
out = Path(__file__).resolve().parent.parent / "index.html"
dash.render(spec, out)
print("Wrote", out)
for x in spec["insights"]:
    print(" -", x)
