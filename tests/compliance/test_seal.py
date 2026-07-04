from datetime import datetime, timedelta

from verifly.compliance import seal as seal_mod
from verifly.compliance.store import SealStore


def test_issue_sets_90_day_expiry_and_persists(tmp_path):
    store = SealStore(tmp_path / "seals.json")
    now = datetime(2026, 6, 27, 12, 0, 0)
    s = seal_mod.issue({"role": "deployer", "chatbot": True}, store, org="Acme", now=now)
    assert s.org == "Acme" and s.signature is None
    assert datetime.fromisoformat(s.expires_at) - now == timedelta(days=90)
    got = store.get(s.id)
    assert got is not None and got.id == s.id


def test_issue_persists_gap_count(tmp_path):
    store = SealStore(tmp_path / "seals.json")
    s = seal_mod.issue({"role": "deployer"}, store, gap_count=2)
    got = store.get(s.id)
    assert got is not None and got.gap_count == 2


def test_get_missing_returns_none(tmp_path):
    assert SealStore(tmp_path / "seals.json").get("nope") is None


def test_concurrent_saves_lose_nothing(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    store = SealStore(tmp_path / "seals.json")
    with ThreadPoolExecutor(max_workers=8) as pool:
        seals = list(pool.map(
            lambda i: seal_mod.issue({"n": i}, store), range(20)))
    for s in seals:
        assert store.get(s.id) is not None
