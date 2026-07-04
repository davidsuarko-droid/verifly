from fastapi.testclient import TestClient

from verifly.web import app

client = TestClient(app)


def test_audit_get_serves_form():
    r = client.get("/audit")
    assert r.status_code == 200 and "not legal advice" in r.text.lower()


def test_audit_post_returns_report_and_seal():
    r = client.post("/audit", data={"role": "deployer", "chatbot": "true",
                                    "chatbot_disclosed": "false"})
    j = r.json()
    assert j["report"]["gap_count"] == 1
    assert "disclaimer" in j and j["seal_id"]
    page = client.get(f"/seal/{j['seal_id']}")
    assert page.status_code == 200 and "self-assessment" in page.text.lower()


def test_seal_page_with_gaps_is_not_a_clean_badge():
    # A seal issued with open gaps must show the count, never a bare "Valid".
    r = client.post("/audit", data={"role": "deployer", "chatbot": "true",
                                    "chatbot_disclosed": "false"})
    page = client.get(f"/seal/{r.json()['seal_id']}").text
    assert "1 open gap" in page
    assert ">Valid<" not in page


def test_seal_page_zero_gaps():
    r = client.post("/audit", data={"role": "deployer", "chatbot": "true",
                                    "chatbot_disclosed": "true"})
    j = r.json()
    assert j["report"]["gap_count"] == 0
    page = client.get(f"/seal/{j['seal_id']}").text
    assert "0 open gaps" in page


def test_seal_unknown_is_404():
    assert client.get("/seal/deadbeef").status_code == 404


def test_pages_cross_link():
    assert 'href="/audit"' in client.get("/").text
    assert 'href="/"' in client.get("/audit").text


def test_rate_limiter_blocks_after_limit():
    from verifly import web

    web._rate.pop("203.0.113.9", None)
    allowed = sum(0 if web._rate_limited("203.0.113.9") else 1
                  for _ in range(web.RATE_LIMIT + 5))
    assert allowed == web.RATE_LIMIT
    web._rate.pop("203.0.113.9", None)
