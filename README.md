# loresama-profiles

Profile catalog for [LoreSama](https://github.com/sitasp/loresama). `base` and `coding` are the shared defaults. `cybersecurity` is discovery-first: a goal is optional, raw logs stay 30 days, and target hosts and credentials are redacted.

LoreSama still keeps copies under `profile-spec/profiles` so its tests run without this checkout. Load this repo with either of:

```bash
export LORESAMA_PROFILES=/path/to/loresama-profiles/profiles
```

```bash
export LORESAMA_PROFILES_GIT=https://github.com/sitasp/loresama-profiles.git
export LORESAMA_PROFILES_REF=main
```

`LORESAMA_PROFILES` wins over the git checkout. If neither is set, LoreSama uses its in-repo copies.

## Check

```bash
sh scripts/check-profiles.sh
```

That compares the files with `tests/golden/catalog.json`. To also run the Rust screener, point `LORESAMA_ROOT` at a loresama checkout. That checkout is private, so this repository's CI runs the golden contract only.

```bash
LORESAMA_ROOT=/path/to/loresama sh scripts/check-profiles.sh
```

Context tags `ctf`, `lab`, `research`, `bounty`, and `pentest` specialise the cybersecurity profile. They are not separate products.
