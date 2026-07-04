"""Core verification — the only module that touches the c2pa SDK.

Reads an existing C2PA manifest from a file and reports the facts truthfully.
It does NOT sign, does NOT store the file, does NOT decide whether to trust the
content — it only states what the cryptography says.
"""

from __future__ import annotations

from pathlib import Path

import c2pa

from .models import VerifyResult, VerdictState

# c2pa validation states that mean the signature checks out. "Trusted" also
# means the signer chains to a known trust list.
_VALID_STATES = {"Valid", "Trusted"}

# IPTC digitalSourceType codes (suffix after the last '/') that mean the content
# came from a TRAINED model — i.e. generative AI, what Art. 50 targets.
_AI_SOURCE_TYPES = {
    "trainedAlgorithmicMedia",
    "compositeWithTrainedAlgorithmicMedia",
}
# Codes that mean a human captured a real scene.
_HUMAN_SOURCE_TYPES = {
    "digitalCapture",
    "negativeFilm",
    "positiveFilm",
    "print",
    "minorHumanEdits",
}


def classify_origin(manifest: dict) -> tuple[str, str | None]:
    """Read the declared origin from a manifest's `digitalSourceType` marker.

    Returns (origin, raw_code). `origin` is one of "ai-generated",
    "human-created", "unknown". We only trust the machine-readable marker — no
    pixel guessing. A non-AI/non-human or absent code yields "unknown", with the
    raw code preserved for transparency. Honest by construction: unknown is not
    a claim that a human made it.
    """
    raw: str | None = None
    for assertion in manifest.get("assertions", []):
        label = assertion.get("label", "")
        if not label.startswith("c2pa.actions"):
            continue
        for action in (assertion.get("data") or {}).get("actions", []):
            uri = action.get("digitalSourceType")
            if uri:
                raw = uri.rsplit("/", 1)[-1]
                break
        if raw:
            break

    if raw in _AI_SOURCE_TYPES:
        return "ai-generated", raw
    if raw in _HUMAN_SOURCE_TYPES:
        return "human-created", raw
    return "unknown", raw


def verify(path: str | Path) -> VerifyResult:
    """Verify the C2PA provenance of a single file."""
    path = Path(path)
    if not path.exists():
        return VerifyResult(state=VerdictState.ERROR, detail=f"file not found: {path}")

    try:
        with c2pa.Reader(str(path)) as reader:
            validation_state = reader.get_validation_state()
            manifest = reader.get_active_manifest() or {}
    except c2pa.C2paError.ManifestNotFound:
        return VerifyResult(state=VerdictState.NO_MANIFEST)
    except c2pa.C2paError.NotSupported as e:
        return VerifyResult(state=VerdictState.UNSUPPORTED, detail=str(e))
    except c2pa.C2paError as e:
        return VerifyResult(state=VerdictState.ERROR, detail=f"{type(e).__name__}: {e}")

    state = VerdictState.VALID if validation_state in _VALID_STATES else VerdictState.INVALID
    signature_info = manifest.get("signature_info") or {}
    detail = None if state is VerdictState.VALID else f"validation state: {validation_state}"
    ai_origin, source_type_raw = classify_origin(manifest)

    return VerifyResult(
        state=state,
        validation_state=validation_state,
        trusted=(validation_state == "Trusted"),
        claim_generator=manifest.get("claim_generator"),
        issuer=signature_info.get("issuer"),
        signed_time=signature_info.get("time"),
        assertions=[a.get("label", "") for a in manifest.get("assertions", []) if a.get("label")],
        ai_origin=ai_origin,
        source_type_raw=source_type_raw,
        detail=detail,
    )
