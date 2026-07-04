"""Load Art. 50 obligations from rules.yaml into Rule objects."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from .models import Rule

_RULES_PATH = Path(__file__).parent / "rules.yaml"


@lru_cache(maxsize=1)
def load_rules() -> dict[str, Rule]:
    """Return all obligations keyed by id. Cached; rules are static data."""
    entries = yaml.safe_load(_RULES_PATH.read_text(encoding="utf-8"))
    rules = {}
    for entry in entries:
        entry = {k: (v.strip() if isinstance(v, str) else v) for k, v in entry.items()}
        rules[entry["id"]] = Rule(**entry)
    return rules
