"""JSON-file registry for seals. Stores seal metadata only — never user files."""

from __future__ import annotations

import fcntl
import json
from pathlib import Path

from .models import Seal


class SealStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def _load(self) -> dict:
        if not self.path.exists():
            return {}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self, seal: Seal) -> None:
        # flock across load+write so concurrent saves don't drop each other.
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock = self.path.with_suffix(".lock")
        with open(lock, "w") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            try:
                data = self._load()
                data[seal.id] = seal.to_dict()
                self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)

    def get(self, seal_id: str) -> Seal | None:
        record = self._load().get(seal_id)
        return Seal(**record) if record else None
