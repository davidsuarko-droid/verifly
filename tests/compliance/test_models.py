from datetime import datetime, timedelta

from verifly.compliance.models import Gap, GapReport, Seal


def test_gap_count_only_counts_gap():
    r = GapReport(gaps=[
        Gap("a", "GAP", "l", "fix", "2026-08-02", "€15M"),
        Gap("b", "OK", "l", "fix", "2026-08-02", "€15M"),
        Gap("c", "N/A", "l", "fix", "2026-08-02", "€15M"),
    ])
    assert r.gap_count == 1
    assert r.to_dict()["gap_count"] == 1
    assert len(r.to_dict()["gaps"]) == 3


def test_seal_expiry():
    issued = datetime(2026, 6, 27, 12, 0, 0)
    s = Seal(id="x", issued_at=issued.isoformat(),
             expires_at=(issued + timedelta(days=90)).isoformat(), answers_hash="h")
    assert s.is_expired(issued + timedelta(days=89)) is False
    assert s.is_expired(issued + timedelta(days=91)) is True
