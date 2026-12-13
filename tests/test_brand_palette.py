"""Deterministic brand palette, typography, and mark check for Quorum."""

from __future__ import annotations

import json
import re
from pathlib import Path

ALLOWED_HEX_UPPER = {
    "#FAF8F3", "#FFFFFF", "#1B1F26", "#5C6470", "#D9D5CC", "#26416B", "#E3EAF4",
    "#D98E04", "#2E7D4F", "#B7791F", "#B3261E", "#8C4A8F",
    "#13110E", "#1E1C19", "#F2EFE8", "#A39E94", "#3A3630", "#8FB3E6", "#22314A",
    "#F2B544", "#6FCF97", "#E0B45A", "#F28B82",
}
# Every token in BRAND.lock (e.g. dark status-fallback) is on-palette too.
_LOCK = json.loads((Path(__file__).resolve().parents[1] / "BRAND.lock").read_text(encoding="utf-8"))
ALLOWED_HEX_UPPER |= {
    v.upper() for theme in ("light", "dark") for v in _LOCK.get(theme, {}).values()
    if isinstance(v, str) and v.startswith("#")
}
REQUIRED_FONTS = ("Space Grotesk", "Inter", "JetBrains Mono")


def check_project_branding(root: Path) -> dict[str, object]:
    """Audit SVG marks, HTML workbench CSS tokens, and typography across Quorum."""
    violations: list[str] = []
    checked_files: list[str] = []

    for rel in ("docs/quorum-mark.svg", "docs/quorum-mark-dark.svg"):
        p = root / rel
        if not p.exists():
            violations.append(f"missing brand mark: {rel}")
            continue
        checked_files.append(rel)
        text = p.read_text(encoding="utf-8")
        for hx in re.findall(r"#[0-9a-fA-F]{6}\b", text):
            if hx.upper() not in ALLOWED_HEX_UPPER:
                violations.append(f"off-palette hex {hx} in {rel}")

    for rel in ("docs/index.html", "evidence/workbench.html", "video/cards/title-card.html", "video/cards/end-card.html"):
        p = root / rel
        if not p.exists():
            continue
        checked_files.append(rel)
        html_text = p.read_text(encoding="utf-8")
        style_section = html_text.split("<script", 1)[0]
        for hx in re.findall(r"#[0-9a-fA-F]{6}\b", style_section):
            if hx.upper() not in ALLOWED_HEX_UPPER:
                violations.append(f"off-palette CSS hex {hx} in {rel}")
        for font in REQUIRED_FONTS:
            if font not in html_text:
                violations.append(f"missing locked font {font} in {rel}")

    readme = root / "README.md"
    if readme.exists():
        checked_files.append("README.md")
        if "quorum-mark.svg" not in readme.read_text(encoding="utf-8"):
            violations.append("README.md missing quorum-mark.svg header mark")

    return {
        "ok": len(violations) == 0,
        "checked_files": checked_files,
        "allowed_palette_count": len(ALLOWED_HEX_UPPER),
        "required_fonts": list(REQUIRED_FONTS),
        "violations": violations,
    }


def test_brand_palette_and_mark_consistency() -> None:
    root = Path(__file__).resolve().parents[1]
    report = check_project_branding(root)
    assert report["ok"], f"Brand consistency violations: {report['violations']}"
    # Save repeatable JSON report alongside evidence
    out = root / "evidence" / "brand_palette_check.json"
    if (root / "evidence").exists():
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
