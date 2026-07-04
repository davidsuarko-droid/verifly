"""Data types for the Art. 50 gap-tool. No c2pa dependency; pure data."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class Rule:
    """An Art. 50 obligation, loaded from rules.yaml."""

    id: str
    applies_to: str  # "deployer" | "provider"
    law_text: str
    remedy: str
    deadline: str  # ISO date
    fine_exposure: str
    exception: str | None = None


@dataclass
class Gap:
    """One obligation evaluated against a business's answers."""

    rule_id: str
    status: str  # "GAP" | "OK" | "N/A"
    law_text: str
    remedy: str
    deadline: str
    fine_exposure: str
    note: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class GapReport:
    gaps: list[Gap] = field(default_factory=list)

    @property
    def gap_count(self) -> int:
        return sum(1 for g in self.gaps if g.status == "GAP")

    def to_dict(self) -> dict:
        return {"gap_count": self.gap_count, "gaps": [g.to_dict() for g in self.gaps]}


@dataclass
class Seal:
    """A 90-day self-assessment seal. `signature` reserved for phase 2."""

    id: str
    issued_at: str  # ISO datetime
    expires_at: str  # ISO datetime
    answers_hash: str
    # Open gaps at issue time — shown on the seal page so a seal with gaps
    # never reads as a clean bill of health.
    gap_count: int = 0
    org: str | None = None
    email: str | None = None
    signature: str | None = None

    def is_expired(self, now: datetime) -> bool:
        return now > datetime.fromisoformat(self.expires_at)

    def to_dict(self) -> dict:
        return asdict(self)
