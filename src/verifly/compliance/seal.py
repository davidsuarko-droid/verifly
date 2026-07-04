"""Issue a 90-day self-assessment seal. `signature` is reserved for phase 2
(the real cryptographic stamp signed with the owner's private key).
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta
from uuid import uuid4

from .models import Seal
from .store import SealStore

VALIDITY_DAYS = 90


def _hash_answers(answers: dict) -> str:
    canonical = json.dumps(answers, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def issue(
    answers: dict,
    store: SealStore,
    *,
    gap_count: int = 0,
    org: str | None = None,
    email: str | None = None,
    now: datetime | None = None,
) -> Seal:
    now = now or datetime.now()
    seal = Seal(
        id=uuid4().hex,
        issued_at=now.isoformat(),
        expires_at=(now + timedelta(days=VALIDITY_DAYS)).isoformat(),
        answers_hash=_hash_answers(answers),
        gap_count=gap_count,
        org=org,
        email=email,
        signature=None,
    )
    store.save(seal)
    return seal
