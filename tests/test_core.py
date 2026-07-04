"""Core verdict tests against real C2PA fixtures (no mocking of c2pa)."""

from pathlib import Path

import pytest

from verifly import verify
from verifly.models import VerdictState

FIXTURES = Path(__file__).parent / "fixtures"


def test_signed_is_valid():
    r = verify(FIXTURES / "signed.jpg")
    assert r.state is VerdictState.VALID
    assert r.validation_state in {"Valid", "Trusted"}
    # A genuinely signed asset carries a claim generator and an issuer.
    assert r.claim_generator
    assert r.issuer


def test_clean_has_no_manifest():
    r = verify(FIXTURES / "clean.jpg")
    assert r.state is VerdictState.NO_MANIFEST


def test_tampered_is_invalid():
    r = verify(FIXTURES / "tampered.jpg")
    assert r.state is VerdictState.INVALID
    assert r.validation_state == "Invalid"


def test_missing_file_is_error():
    r = verify(FIXTURES / "does-not-exist.jpg")
    assert r.state is VerdictState.ERROR
    assert "not found" in (r.detail or "")


def test_unsupported_type():
    p = FIXTURES / "note.txt"
    p.write_text("not an image")
    try:
        r = verify(p)
        assert r.state is VerdictState.UNSUPPORTED
    finally:
        p.unlink(missing_ok=True)


def test_result_is_json_serializable():
    import json

    r = verify(FIXTURES / "signed.jpg")
    json.dumps(r.to_dict())  # must not raise
