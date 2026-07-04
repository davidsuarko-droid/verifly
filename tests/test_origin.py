"""Origin classification — does the file declare it was AI-generated?

We only read the machine-readable C2PA `digitalSourceType` (IPTC NewsCodes).
No pixel guessing. Absence of the marker is `unknown`, never "human".
"""

from pathlib import Path

from verifly import verify
from verifly.core import classify_origin

FIXTURES = Path(__file__).parent / "fixtures"


def _manifest_with(source_type: str | None) -> dict:
    """Minimal manifest carrying a c2pa.actions assertion (the common shape)."""
    action: dict = {"action": "c2pa.created"}
    if source_type is not None:
        action["digitalSourceType"] = (
            f"http://cv.iptc.org/newscodes/digitalsourcetype/{source_type}"
        )
    return {"assertions": [{"label": "c2pa.actions.v2", "data": {"actions": [action]}}]}


# --- pure mapping (no fixture needed — covers the AI case without an AI file) ---

def test_trained_algorithmic_media_is_ai():
    origin, raw = classify_origin(_manifest_with("trainedAlgorithmicMedia"))
    assert origin == "ai-generated"
    assert raw == "trainedAlgorithmicMedia"


def test_composite_with_trained_is_ai():
    origin, _ = classify_origin(_manifest_with("compositeWithTrainedAlgorithmicMedia"))
    assert origin == "ai-generated"


def test_digital_capture_is_human():
    origin, raw = classify_origin(_manifest_with("digitalCapture"))
    assert origin == "human-created"
    assert raw == "digitalCapture"


def test_plain_algorithmic_is_unknown_but_raw_shown():
    # algorithmicMedia = machine-made but NOT a trained model. Not "AI" in the
    # GenAI sense Art. 50 targets — report unknown, keep the raw code visible.
    origin, raw = classify_origin(_manifest_with("algorithmicMedia"))
    assert origin == "unknown"
    assert raw == "algorithmicMedia"


def test_no_source_type_is_unknown():
    origin, raw = classify_origin(_manifest_with(None))
    assert origin == "unknown"
    assert raw is None


def test_empty_manifest_is_unknown():
    origin, raw = classify_origin({})
    assert origin == "unknown"
    assert raw is None


# --- integration against the real signed fixture (carries algorithmicMedia) ---

def test_signed_fixture_origin():
    r = verify(FIXTURES / "signed.jpg")
    assert r.ai_origin == "unknown"
    assert r.source_type_raw == "algorithmicMedia"


def test_ai_fixture_is_valid_and_ai_generated():
    # ai.jpg: clean.jpg signed with a test cert declaring trainedAlgorithmicMedia
    # — the end-to-end AI case (real signature, not a synthetic manifest dict).
    r = verify(FIXTURES / "ai.jpg")
    assert r.state.name == "VALID"
    assert r.ai_origin == "ai-generated"
    assert r.source_type_raw == "trainedAlgorithmicMedia"


def test_clean_fixture_origin_unknown():
    r = verify(FIXTURES / "clean.jpg")
    assert r.ai_origin == "unknown"
    assert r.source_type_raw is None
