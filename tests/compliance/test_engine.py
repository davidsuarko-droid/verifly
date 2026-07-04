from verifly.compliance.engine import evaluate


def _status(report, rid):
    return next((g.status for g in report.gaps if g.rule_id == rid), None)


def test_deployer_chatbot_undisclosed_is_gap():
    r = evaluate({"role": "deployer", "chatbot": True, "chatbot_disclosed": False})
    assert _status(r, "art-50-1") == "GAP" and r.gap_count == 1


def test_deployer_chatbot_disclosed_is_ok():
    r = evaluate({"role": "deployer", "chatbot": True, "chatbot_disclosed": True})
    assert _status(r, "art-50-1") == "OK"


def test_deployer_publish_with_exception_is_na():
    r = evaluate({"role": "deployer", "publishes_ai_media": True, "publish_exception": True})
    assert _status(r, "art-50-4") == "N/A"


def test_provider_full_image_unmarked_is_gap():
    r = evaluate({"role": "provider", "generates": True,
                  "modalities": {"image": {"generation": "full", "marked": False}}})
    assert _status(r, "art-50-2-image") == "GAP"


def test_provider_assistive_text_is_na():
    r = evaluate({"role": "provider", "generates": True,
                  "modalities": {"text": {"generation": "assistive", "marked": False}}})
    assert _status(r, "art-50-2-text") == "N/A"


def test_provider_full_marked_is_ok():
    r = evaluate({"role": "provider", "generates": True,
                  "modalities": {"video": {"generation": "full", "marked": True}}})
    assert _status(r, "art-50-2-video") == "OK"


def test_emotion_recognition_flag():
    r = evaluate({"role": "both", "emotion_recognition": True})
    assert _status(r, "art-50-3") == "GAP"


def test_no_compliant_language_anywhere():
    r = evaluate({"role": "deployer", "chatbot": True, "chatbot_disclosed": True})
    blob = str(r.to_dict()).lower()
    assert "compliant" not in blob and "certified" not in blob
