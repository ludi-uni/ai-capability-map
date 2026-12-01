"""Check release metadata without executing catalog resources."""
import json
import re
from pathlib import Path

def check(root):
    config = json.loads((root / "release.json").read_text(encoding="utf-8"))
    if set(config) != {"tag", "title", "notes", "prerelease"}:
        raise ValueError("unexpected release fields")
    if not isinstance(config["tag"], str) or not re.fullmatch(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", config["tag"]):
        raise ValueError("invalid release tag")
    if not isinstance(config["title"], str) or not config["title"].strip() or any(c in config["title"] for c in "\r\n"):
        raise ValueError("invalid release title")
    if type(config["prerelease"]) is not bool:
        raise ValueError("prerelease must be boolean")
    expected = f"releases/{config['tag']}.md"
    if config["notes"] != expected:
        raise ValueError("invalid release notes path")
    path = root / expected
    if not path.is_file() or path.resolve().parent != (root / "releases").resolve() or not path.read_text(encoding="utf-8").strip():
        raise ValueError("missing or invalid release notes")
    return config

if __name__ == "__main__":
    check(Path(__file__).resolve().parents[1])
    print("Release metadata valid")
