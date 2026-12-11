"""Check generated browser JavaScript syntax with Node.js (CI)."""
import re
import subprocess
import tempfile
from pathlib import Path
from build_site import build

ROOT = Path(__file__).resolve().parents[1]


def main():
    page = build(ROOT)
    scripts = re.findall(r"<script>(.*?)</script>", page, flags=re.S)
    if len(scripts) != 1:
        raise ValueError("Expected exactly one executable browser script")
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "site.js"
        path.write_text(scripts[0], encoding="utf-8")
        subprocess.run(["node", "--check", str(path)], check=True)


if __name__ == "__main__":
    main()
