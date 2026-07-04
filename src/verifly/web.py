"""Thin FastAPI uploader. One page, no persistence.

Neutrality in code: the uploaded file is written to a temp path, verified, and
deleted immediately. We never keep the file and never see the flow.
"""

from __future__ import annotations

import html
import tempfile
import time
from collections import defaultdict, deque
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse

from .compliance import seal as seal_mod
from .compliance.engine import evaluate
from .compliance.questions import normalize
from .compliance.store import SealStore
from .core import verify

app = FastAPI(title="Verifly", description="Neutral C2PA verifier")

MAX_BYTES = 50 * 1024 * 1024  # 50 MB
ALLOWED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff", ".avif", ".mp4", ".pdf"}

# Self-assessment, not legal certification — shown on every audit/seal surface.
DISCLAIMER = "Self-assessment tool, not legal advice. Verifly does not legally certify compliance."

_TEMPLATES = Path(__file__).parent / "templates"
_PAGE = (_TEMPLATES / "index.html").read_text(encoding="utf-8")
_AUDIT_PAGE = (_TEMPLATES / "audit.html").read_text(encoding="utf-8")

# Seal registry: metadata only (id/date/expiry/org/email), never user files.
_SEAL_STORE = SealStore(Path(__file__).parent.parent.parent / "data" / "seals.json")

# In-memory per-IP limit on seal issuance; enough to stop scripted disk-fill.
RATE_LIMIT = 10
RATE_WINDOW = 60.0  # seconds
_rate: dict[str, deque] = defaultdict(deque)


def _rate_limited(ip: str) -> bool:
    now = time.monotonic()
    q = _rate[ip]
    while q and now - q[0] > RATE_WINDOW:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return _PAGE


@app.get("/audit", response_class=HTMLResponse)
def audit_form() -> str:
    return _AUDIT_PAGE


@app.post("/audit")
async def audit_submit(request: Request):
    ip = request.client.host if request.client else "unknown"
    if _rate_limited(ip):
        return JSONResponse({"error": "too many requests, try again in a minute"}, status_code=429)
    form = await request.form()
    data = {k: v for k, v in form.items()}
    data["modalities"] = form.getlist("modalities")
    answers = normalize(data)
    report = evaluate(answers)
    seal = seal_mod.issue(
        answers,
        _SEAL_STORE,
        gap_count=report.gap_count,
        org=(form.get("org") or None),
        email=(form.get("email") or None),
    )
    return JSONResponse({
        "report": report.to_dict(),
        "disclaimer": DISCLAIMER,
        "seal_id": seal.id,
    })


@app.get("/seal/{seal_id}", response_class=HTMLResponse)
def seal_status(seal_id: str):
    seal = _SEAL_STORE.get(seal_id)
    if seal is None:
        return HTMLResponse("<h1>Seal not found</h1>", status_code=404)
    expired = seal.is_expired(datetime.now())
    # The headline is the gap count, never a bare "Valid" — a seal with open
    # gaps must not read as a clean bill of health. Expiry is a second status.
    gaps = seal.gap_count
    state = f"{gaps} open gap{'s' if gaps != 1 else ''}"
    color = "#1a8a3a" if gaps == 0 else "#b45309"
    validity = "EXPIRED — renew required" if expired else html.escape(seal.expires_at)
    validity_color = "#c62828" if expired else "inherit"
    issued_date = html.escape(seal.issued_at[:10])
    org = html.escape(seal.org) if seal.org else "—"
    return HTMLResponse(f"""<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Verifly seal {html.escape(seal.id)}</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:560px;margin:8vh auto;padding:0 1rem;}}
.state{{font-size:1.4rem;font-weight:700;color:{color};}}
dl{{display:grid;grid-template-columns:max-content 1fr;gap:.25rem .9rem;}}
dt{{opacity:.6;}}dd{{margin:0;}}.sub{{opacity:.65;}}</style></head><body>
<h1>Verifly self-assessment seal</h1>
<p class="state">Self-assessment on {issued_date}: {state}</p>
<dl>
  <dt>Organisation</dt><dd>{org}</dd>
  <dt>Seal ID</dt><dd>{html.escape(seal.id)}</dd>
  <dt>Issued</dt><dd>{html.escape(seal.issued_at)}</dd>
  <dt>Expires</dt><dd style="color:{validity_color}">{validity}</dd>
</dl>
<p class="sub">{DISCLAIMER}</p>
</body></html>""")


@app.post("/verify")
async def verify_upload(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        return JSONResponse({"error": f"unsupported file type: {suffix or 'unknown'}"}, status_code=400)

    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        return JSONResponse({"error": "file too large (max 50 MB)"}, status_code=413)

    tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    try:
        tmp.write(data)
        tmp.close()
        result = verify(tmp.name)
    finally:
        Path(tmp.name).unlink(missing_ok=True)  # never keep the file

    return JSONResponse(result.to_dict())
