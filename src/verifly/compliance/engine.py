"""Map questionnaire answers to a GapReport. Rules-driven, neutral output.

Emits only GAP / OK / N/A — never a "compliant" verdict. Each Gap carries the
Rule metadata (law text, remedy, deadline, fine exposure) for the report.
"""

from __future__ import annotations

from .models import Gap, GapReport, Rule
from .rules import load_rules

_MODALITIES = ("text", "image", "audio", "video")


def _gap(rule: Rule, status: str, note: str | None = None) -> Gap:
    return Gap(
        rule_id=rule.id,
        status=status,
        law_text=rule.law_text,
        remedy=rule.remedy,
        deadline=rule.deadline,
        fine_exposure=rule.fine_exposure,
        note=note,
    )


def evaluate(answers: dict) -> GapReport:
    rules = load_rules()
    role = answers.get("role", "")
    is_deployer = role in ("deployer", "both")
    is_provider = role in ("provider", "both")
    gaps: list[Gap] = []

    if is_deployer:
        if answers.get("chatbot"):
            disclosed = answers.get("chatbot_disclosed", False)
            gaps.append(_gap(rules["art-50-1"], "OK" if disclosed else "GAP"))
        if answers.get("publishes_ai_media"):
            rule = rules["art-50-4"]
            if answers.get("publish_exception"):
                gaps.append(_gap(rule, "N/A", rule.exception))
            else:
                gaps.append(_gap(rule, "GAP"))

    if is_provider and answers.get("generates"):
        modalities = answers.get("modalities") or {}
        for name in _MODALITIES:
            spec = modalities.get(name)
            if not spec:
                continue
            rule = rules[f"art-50-2-{name}"]
            if spec.get("generation") == "assistive":
                gaps.append(_gap(rule, "N/A", rule.exception))
            elif spec.get("marked"):
                gaps.append(_gap(rule, "OK"))
            else:
                gaps.append(_gap(rule, "GAP"))

    if answers.get("emotion_recognition"):
        gaps.append(_gap(rules["art-50-3"], "GAP"))

    return GapReport(gaps=gaps)
