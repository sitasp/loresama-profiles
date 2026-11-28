# Layout

`profiles/` is the catalog the LoreSama loader reads. `schema/profile.schema.json` describes a resolved profile. Child files omit keys they inherit, so they are not themselves complete schema documents until LoreSama merges them.

`tests/golden/catalog.json` pins trust order, retention, and the cybersecurity discovery flags. `corpus/bad/` holds profiles the screener must reject. The Rust suite that walks that corpus lives in loresama; this repo keeps the fixture next to the catalog so the two stay easy to move together.
