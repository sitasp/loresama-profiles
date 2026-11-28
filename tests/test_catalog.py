import json
from pathlib import Path

from scripts.screen import problems

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_matches_the_golden_file():
    assert problems() == []


def test_golden_file_pins_discovery_and_retention():
    golden = json.loads((ROOT / "tests" / "golden" / "catalog.json").read_text())
    assert golden["cybersecurity"]["discovery_first"] is True
    assert golden["cybersecurity"]["raw_logs_days"] == 30
    assert golden["base"]["trust_levels"] == ["secondhand", "observed", "experienced"]
    assert golden["base"]["cybersecurity_days"] == 30
    assert golden["coding"]["raw_logs_days"] == 90


def test_bad_discovery_fixture_is_present():
    bad = json.loads((ROOT / "corpus" / "bad" / "discovery-not-bool.json").read_text())
    assert bad["discovery_first"] == "yes"
