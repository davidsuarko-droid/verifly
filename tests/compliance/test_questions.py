from verifly.compliance.questions import QUESTIONNAIRE, normalize


def test_questionnaire_has_router_first():
    assert QUESTIONNAIRE[0]["id"] == "role"


def test_normalize_builds_modalities():
    form = {"role": "provider", "generates": "true", "modalities": ["image"],
            "modality_image_generation": "full", "modality_image_marked": "false"}
    a = normalize(form)
    assert a["role"] == "provider" and a["generates"] is True
    assert a["modalities"]["image"] == {"generation": "full", "marked": False}


def test_normalize_booleans():
    a = normalize({"role": "deployer", "chatbot": "true", "chatbot_disclosed": "false"})
    assert a["chatbot"] is True and a["chatbot_disclosed"] is False
