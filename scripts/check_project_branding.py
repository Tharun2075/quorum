#!/usr/bin/env python3
"""Check every Quorum page, card and mark against BRAND.lock.

    python scripts/check_project_branding.py [--out PATH]

The allowed colours come from BRAND.lock (light, dark and chart sets), never
from a hand-kept list. Scans the SVG marks, docs/index.html,
evidence/workbench.html and every video/cards/*.html (title-card-v6 included).
Writes the report to evidence/brand_palette_check.json (or --out) and exits 0
only when there are no violations.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FONTS = ("Space Grotesk", "Inter", "JetBrains Mono")
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def allowed_palette(lock: dict) -> set[str]:
    values = list(lock["light"].values()) + list(lock["dark"].values()) + list(lock["chart"])
    return {v.upper() for v in values}


def check(root: Path) -> dict[str, object]:
    lock = json.loads((root / "BRAND.lock").read_text(encoding="utf-8"))
    allowed = allowed_palette(lock)
    violations: list[str] = []
    checked: list[str] = []

    for theme in ("light", "dark"):
        if "status-fallback" not in lock[theme]:
            violations.append(f"BRAND.lock {theme} lacks status-fallback")

    for rel in ("docs/quorum-mark.svg", "docs/quorum-mark-dark.svg"):
        p = root / rel
        if not p.exists():
            violations.append(f"missing brand mark: {rel}")
            continue
        checked.append(rel)
        for hx in HEX.findall(p.read_text(encoding="utf-8")):
            if hx.upper() not in allowed:
                violations.append(f"off-palette hex {hx} in {rel}")

    pages = ["docs/index.html", "evidence/workbench.html"]
    pages += sorted(str(p.relative_to(root)) for p in (root / "video" / "cards").glob("*.html"))
    for rel in pages:
        p = root / rel
        if not p.exists():
            continue
        checked.append(rel)
        text = p.read_text(encoding="utf-8")
        style = text.split("<script", 1)[0]
        for hx in HEX.findall(style):
            if hx.upper() not in allowed:
                violations.append(f"off-palette CSS hex {hx} in {rel}")
        for font in REQUIRED_FONTS:
            if font not in text:
                violations.append(f"missing locked font {font} in {rel}")

    readme = root / "README.md"
    if readme.exists():
        checked.append("README.md")
        if "quorum-mark.svg" not in readme.read_text(encoding="utf-8"):
            violations.append("README.md missing quorum-mark.svg header mark")

    return {
        "ok": not violations,
        "source": "BRAND.lock",
        "checked_files": checked,
        "allowed_palette_count": len(allowed),
        "status_fallback": {t: lock[t].get("status-fallback") for t in ("light", "dark")},
        "required_fonts": list(REQUIRED_FONTS),
        "violations": violations,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path, default=None, help="default: <root>/evidence/brand_palette_check.json")
    args = ap.parse_args()
    report = check(args.root)
    out = args.out or args.root / "evidence" / "brand_palette_check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for v in report["violations"]:
        print(f"FAIL {v}")
    print(f"{'OK' if report['ok'] else 'FAIL'}: {len(report['checked_files'])} files checked against BRAND.lock -> {out}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
