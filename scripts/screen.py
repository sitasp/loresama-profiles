"""Contract checks for the profile catalog.

The Rust screener in loresama is the authority. This script is what CI can run
without that private checkout. Set LORESAMA_ROOT to also run `loresama profile check`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / "profiles"
GOLDEN = ROOT / "tests" / "golden" / "catalog.json"
SEMVER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def problems() -> list[str]:
    found: list[str] = []
    golden = load(GOLDEN)
    files = {path.stem: load(path) for path in sorted(PROFILES.glob("*.json"))}
    for name in ("base", "coding", "cybersecurity"):
        if name not in files:
            found.append(f"missing profile {name}")
    if found:
        return found
    base = files["base"]
    if base.get("trust_levels") != golden["base"]["trust_levels"]:
        found.append("base trust_levels drifted from the golden catalog")
    if base.get("tiers") != golden["base"]["tiers"]:
        found.append("base tiers drifted from the golden catalog")
    if base.get("retention", {}).get("raw_logs_days") != golden["base"]["raw_logs_days"]:
        found.append("base raw_logs_days drifted")
    domains = base.get("retention", {}).get("by_domain", {})
    if domains.get("cybersecurity") != golden["base"]["cybersecurity_days"]:
        found.append("cybersecurity retention must stay 30 days on base")
    if domains.get("coding") != golden["base"]["coding_days"]:
        found.append("coding retention must stay 90 days on base")
    weights = base.get("trust_weights", {})
    if not (weights.get("secondhand", 1) < weights.get("observed", 0) < weights.get("experienced", 0)):
        found.append("trust weights must increase secondhand < observed < experienced")
    coding = files["coding"]
    if coding.get("inherits") != "base":
        found.append("coding must inherit base")
    if coding.get("retention", {}).get("raw_logs_days") != 90:
        found.append("coding raw logs stay 90 days")
    cyber = files["cybersecurity"]
    expect = golden["cybersecurity"]
    if cyber.get("inherits") != expect["inherits"]:
        found.append("cybersecurity must inherit base")
    if cyber.get("discovery_first") is not True:
        found.append("cybersecurity discovery_first must be true")
    if cyber.get("detailed_logging") is not True:
        found.append("cybersecurity detailed_logging must be true")
    if cyber.get("retention", {}).get("raw_logs_days") != expect["raw_logs_days"]:
        found.append("cybersecurity raw logs must be 30 days")
    kinds = cyber.get("success_check_kinds") or []
    for kind in expect["success_check_kinds"]:
        if kind not in kinds:
            found.append(f"cybersecurity missing success check {kind}")
    weights = cyber.get("context_weights") or {}
    for tag in expect["context_tags"]:
        if tag not in weights:
            found.append(f"cybersecurity missing context tag {tag}")
    extra = cyber.get("redaction_extra") or []
    if not extra:
        found.append("cybersecurity redaction_extra is required")
    for pattern in extra:
        try:
            re.compile(pattern)
        except re.error as err:
            found.append(f"redaction_extra does not compile: {err}")
    for name, doc in files.items():
        if not SEMVER.match(str(doc.get("version", ""))):
            found.append(f"{name} version must be semver")
        if doc.get("name") != name:
            found.append(f"{name} file name and name field differ")
    bad = load(ROOT / "corpus" / "bad" / "discovery-not-bool.json")
    if isinstance(bad.get("discovery_first"), bool):
        found.append("discovery-not-bool fixture should not be a boolean")
    return found


def rust_screen() -> list[str]:
    raw = __import__("os").environ.get("LORESAMA_ROOT", "").strip()
    if not raw:
        return []
    root = Path(raw)
    if not root.is_dir():
        return [f"LORESAMA_ROOT {root} is not a directory"]
    manifest = root / "Cargo.toml"
    if not manifest.is_file():
        return [f"LORESAMA_ROOT {root} has no Cargo.toml"]
    found = []
    for profile in sorted(PROFILES.glob("*.json")):
        cmd = [
            "cargo",
            "run",
            "--manifest-path",
            str(manifest),
            "-q",
            "-p",
            "loresama-cli",
            "--",
            "--profile-root",
            str(PROFILES),
            "profile",
            "check",
            str(profile),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            found.append(result.stderr.strip() or result.stdout.strip() or f"{profile.name} failed")
    return found


def main() -> int:
    found = problems() + rust_screen()
    if found:
        for item in found:
            print(item, file=sys.stderr)
        return 1
    print("profiles ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
