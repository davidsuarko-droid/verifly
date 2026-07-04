"""Verdict data model — pure dataclass, no c2pa dependency.

Kept free of c2pa imports so it is trivial to test and serialize.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum


class VerdictState(str, Enum):
    """The four honest outcomes Verifly reports. No 'trust' judgement here —
    we report facts, not whether to believe the content."""

    VALID = "VALID"            # manifest present, signature cryptographically valid
    INVALID = "INVALID"        # manifest present but signature/hash does not match
    NO_MANIFEST = "NO_MANIFEST"  # no C2PA manifest embedded
    UNSUPPORTED = "UNSUPPORTED"  # file type c2pa cannot read
    ERROR = "ERROR"            # unexpected failure while reading


@dataclass
class VerifyResult:
    state: VerdictState
    # Raw c2pa validation state ("Valid" / "Invalid" / "Trusted"), if a manifest was read.
    validation_state: str | None = None
    # True when the signer cert chains to a configured trust list.
    trusted: bool = False
    claim_generator: str | None = None
    issuer: str | None = None
    signed_time: str | None = None
    assertions: list[str] = field(default_factory=list)
    # Declared origin from the C2PA `digitalSourceType` marker, if present.
    # "ai-generated" only for trained-model (GenAI) markers; "human-created" for
    # camera/scan; "unknown" otherwise. Absence of a marker is NOT "human".
    ai_origin: str = "unknown"
    # Raw IPTC digitalSourceType code (suffix), kept visible for transparency.
    source_type_raw: str | None = None
    # Failure detail for INVALID / UNSUPPORTED / ERROR.
    detail: str | None = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d["state"] = self.state.value
        return d
