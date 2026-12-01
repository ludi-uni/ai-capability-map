"""Query fixed public registry metadata controls; never fetch package bytes."""
import json
import sys
from pathlib import Path
from unittest.mock import Mock
from package_identity import lookup, release_url

def confirmed(result):
    return (result["status"] == "registry_release_confirmed"
            and result["registry_release_confirmed"] is True
            and result["artifact_identity_verified"] is False
            and result["enabler_identity_verified"] is False
            and bool(result.get("distributions"))
            and result.get("registry_version") == result["version"])

def run():
    controls = {}
    for key, ecosystem, name, version in (
        ("pypi_release", "PyPI", "urllib3", "1.26.17"),
        ("npm_release", "npm", "playwright", "1.51.1"),
        ("npm_scoped_release", "npm", "@playwright/test", "1.51.1"),
    ):
        result = lookup(ecosystem, name, version)
        controls[key] = {"pass": confirmed(result), "response": result}
    for key, ecosystem, name, version in (
        ("pypi_missing_control", "PyPI", "acm-synthetic-control-7d9b12d60c", "0.0.0"),
        ("npm_missing_control", "npm", "acm-synthetic-control-7d9b12d60c", "0.0.0"),
    ):
        result = lookup(ecosystem, name, version)
        controls[key] = {"pass": result["status"] == "not_found_reported"
                         and result.get("http_status") == 404
                         and result["registry_release_confirmed"] is False
                         and result["artifact_identity_verified"] is False
                         and result["enabler_identity_verified"] is False,
                         "response": result}
    try:
        release_url("npm", "playwright", "latest")
        rejected = False
    except ValueError:
        rejected = True
    controls["invalid_version"] = {"pass": rejected}
    opener = Mock()
    opener.open.side_effect = TimeoutError("synthetic timeout")
    failure = lookup("PyPI", "urllib3", "1.26.17", opener)
    controls["injected_timeout"] = {"pass": failure["status"] == "unknown"
                                    and failure["registry_release_confirmed"] is False,
                                    "response": failure}
    return controls

if __name__ == "__main__":
    results = run()
    passed = all(v["pass"] for v in results.values())
    Path("package-identity-smoke-results.json").write_text(json.dumps(
        {"passed": passed, "controls": results}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    for name, result in results.items():
        print(f"{name}: {'PASS' if result['pass'] else 'FAIL'}")
    sys.exit(0 if passed else 1)
