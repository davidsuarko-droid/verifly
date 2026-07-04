"""CLI: `verifly verify <file>` — human table or `--json` for scripts."""

from __future__ import annotations

import argparse
import json
import sys

from rich.console import Console
from rich.table import Table

from .core import verify
from .models import VerdictState, VerifyResult

# Verdict colours. Neutral grey for "no info", not red — absence of a manifest
# is not a failure, it is simply unknown provenance.
_COLORS = {
    VerdictState.VALID: "bold green",
    VerdictState.INVALID: "bold red",
    VerdictState.NO_MANIFEST: "dim",
    VerdictState.UNSUPPORTED: "yellow",
    VerdictState.ERROR: "bold red",
}

# Origin badge. "unknown" is neutral grey — absence of a marker is not a claim
# that a human made it.
_ORIGIN = {
    "ai-generated": ("AI-generated", "bold magenta"),
    "human-created": ("Human-created", "bold cyan"),
    "unknown": ("Origin not declared", "dim"),
}


def _render(console: Console, path: str, r: VerifyResult) -> None:
    color = _COLORS[r.state]
    table = Table(title=f"Verifly — {path}", show_header=False)
    verdict = r.state.value + (" (trusted signer)" if r.trusted else "")
    table.add_row("Verdict", f"[{color}]{verdict}[/{color}]")
    o_label, o_color = _ORIGIN.get(r.ai_origin, _ORIGIN["unknown"])
    if r.source_type_raw:
        o_label += f" ({r.source_type_raw})"
    table.add_row("Origin", f"[{o_color}]{o_label}[/{o_color}]")
    if r.claim_generator:
        table.add_row("Created by", r.claim_generator)
    if r.issuer:
        table.add_row("Signed by", r.issuer)
    if r.signed_time:
        table.add_row("Signed at", r.signed_time)
    if r.assertions:
        table.add_row("Assertions", ", ".join(r.assertions))
    if r.detail:
        table.add_row("Detail", r.detail)
    console.print(table)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="verifly", description="Neutral C2PA verifier")
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("verify", help="verify the C2PA provenance of a file")
    v.add_argument("file")
    v.add_argument("--json", action="store_true", help="print raw JSON")
    args = parser.parse_args(argv)

    result = verify(args.file)

    if args.json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        _render(Console(), args.file, result)

    # Exit non-zero only on a true failure (tampered / error), not on missing manifest.
    return 1 if result.state in {VerdictState.INVALID, VerdictState.ERROR} else 0


if __name__ == "__main__":
    sys.exit(main())
