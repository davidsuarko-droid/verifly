from verifly.compliance.rules import load_rules


def test_rules_load_all_obligations():
    rules = load_rules()
    for rid in ["art-50-1", "art-50-4", "art-50-2-text", "art-50-2-image",
                "art-50-2-audio", "art-50-2-video", "art-50-3"]:
        assert rid in rules
    img = rules["art-50-2-image"]
    assert img.applies_to == "provider"
    assert img.deadline == "2026-08-02"
    assert "15M" in img.fine_exposure
    assert img.law_text and img.remedy
