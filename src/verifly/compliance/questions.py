"""Questionnaire definition + form normalization for the Art. 50 audit.

QUESTIONNAIRE drives the web form; normalize() turns its flat submitted fields
into the answers dict consumed by engine.evaluate().
"""

from __future__ import annotations

_MODALITIES = ("text", "image", "audio", "video")

QUESTIONNAIRE: list[dict] = [
    {
        "id": "role",
        "prompt": "What is your role for this AI system?",
        "type": "single",
        "options": [
            {"value": "deployer", "label": "Deployer (you use / publish AI output)"},
            {"value": "provider", "label": "Provider (you build a generative AI system)"},
            {"value": "both", "label": "Both"},
        ],
    },
    # Deployer branch (50.1, 50.4)
    {
        "id": "chatbot",
        "prompt": "Do users interact directly with a chatbot or AI assistant?",
        "type": "bool",
        "show_if": {"role": ["deployer", "both"]},
    },
    {
        "id": "chatbot_disclosed",
        "prompt": "Are users told it is an AI at the first interaction?",
        "type": "bool",
        "show_if": {"chatbot": True},
    },
    {
        "id": "publishes_ai_media",
        "prompt": "Do you publish AI-generated/altered image, audio, video, or public-interest text?",
        "type": "bool",
        "show_if": {"role": ["deployer", "both"]},
    },
    {
        "id": "publish_exception",
        "prompt": "Is it art/satire/fiction, or text under human editorial control?",
        "type": "bool",
        "show_if": {"publishes_ai_media": True},
    },
    # Provider branch (50.2)
    {
        "id": "generates",
        "prompt": "Does your product generate synthetic content for people?",
        "type": "bool",
        "show_if": {"role": ["provider", "both"]},
    },
    {
        "id": "modalities",
        "prompt": "Which modalities does it generate?",
        "type": "multi",
        "options": [{"value": m, "label": m.capitalize()} for m in _MODALITIES],
        "show_if": {"generates": True},
        # each selected modality asks: generation full|assistive, marked yes|no
        "per_option": {
            "generation": ["full", "assistive"],
            "marked": ["true", "false"],
        },
    },
    # Flag (50.3)
    {
        "id": "emotion_recognition",
        "prompt": "Do you operate emotion-recognition or biometric categorisation?",
        "type": "bool",
    },
]

_BOOL_FIELDS = (
    "chatbot",
    "chatbot_disclosed",
    "publishes_ai_media",
    "publish_exception",
    "generates",
    "emotion_recognition",
)


def _as_bool(value) -> bool:
    return str(value).lower() == "true"


def normalize(form: dict) -> dict:
    """Flat submitted form fields -> engine answers dict."""
    answers: dict = {"role": form.get("role", "")}

    for field in _BOOL_FIELDS:
        if field in form:
            answers[field] = _as_bool(form[field])

    selected = form.get("modalities") or []
    if isinstance(selected, str):
        selected = [selected]
    if selected:
        modalities: dict = {}
        for name in selected:
            if name not in _MODALITIES:
                continue
            modalities[name] = {
                "generation": form.get(f"modality_{name}_generation", "full"),
                "marked": _as_bool(form.get(f"modality_{name}_marked", "false")),
            }
        answers["modalities"] = modalities

    return answers
