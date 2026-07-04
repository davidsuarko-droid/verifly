# Verifly

Neutral C2PA content authenticity verifier + EU AI Act Art. 50 self-audit.

**Live:** https://verifly.eu

Verifly reads the [C2PA](https://c2pa.org) manifest embedded in a file and
reports the facts truthfully. It does **not** sign, does **not** store the file,
does **not** run a registry, and does **not** decide whether to trust the
content — it only states what the cryptography says.

This is **Step 1** of a three-step roadmap (free and neutral first, paid later):

1. **Verify Anything** — this tool. Free neutral verifier on real `c2pa-python`.
2. **torn_signature** — voluntary signing with the author's own key (key stays
   with the person, no registry, no surveillance).
3. **Compliance core** — EU AI Act Art. 50 readiness gap-report (`/audit`, live).

## Verdicts

| State | Meaning |
|-------|---------|
| `VALID` | manifest present, signature cryptographically valid |
| `INVALID` | manifest present but signature/hash does not match (tampered/broken) |
| `NO_MANIFEST` | no C2PA manifest — provenance unknown (most files today) |
| `UNSUPPORTED` | file type c2pa cannot read |

A `VALID` signer that also chains to a known trust list is reported as
`trusted`.

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## CLI

```bash
verifly verify path/to/file.jpg          # human-readable table
verifly verify path/to/file.jpg --json   # raw JSON for scripts
```

Exit code is non-zero only for `INVALID` and `ERROR` (not for `NO_MANIFEST`).

## Web (single-page uploader)

```bash
uvicorn verifly.web:app --reload
# open http://127.0.0.1:8000, drop a file
```

The uploaded file is verified in a temp path and deleted immediately — nothing
is kept.

## EU AI Act self-audit (`/audit`)

Article 50 transparency obligations apply from **Aug 2, 2026**. The `/audit`
page asks a few questions about your role (provider / deployer) and returns a
gap report — strictly `GAP | OK | N/A`, with the article text behind every
item — plus a 90-day self-assessment seal (`/seal/<id>`). The seal always shows
the number of open gaps; it is a self-assessment record, not a certification,
and not legal advice.

## Tests

```bash
pytest
```

Fixtures in `tests/fixtures/`: `signed.jpg` (VALID, from the public C2PA test
suite), `clean.jpg` (NO_MANIFEST), `tampered.jpg` (INVALID — signed asset with a
flipped byte), `ai.jpg` (VALID, test-CA signed, declares
`trainedAlgorithmicMedia` — the AI-generated case).
