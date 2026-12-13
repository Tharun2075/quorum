"""One anchor table for the upstream issues: file:line comes from the patch hunks, every doc shows the same block."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import gen_docs  # noqa: E402

openminion = pytest.importorskip("openminion")
SDK = Path(openminion.__file__).resolve().parent
ROWS = gen_docs.anchor_rows()
BLOCK = re.compile(r"<!-- gen:anchors -->\n(.*?)\n<!-- /gen:anchors -->", re.S)


def test_installed_sdk_is_0_1_26():
    from importlib.metadata import version
    assert version("openminion") == "0.1.26"


@pytest.mark.parametrize("row", ROWS, ids=[f"{r['issue']}:{r['symbol']}" for r in ROWS])
def test_line_n_of_installed_file_holds_symbol(row):
    lines = (SDK / row["rel"]).read_text(encoding="utf-8").splitlines()
    assert row["symbol"] in lines[row["line"] - 1], (
        f"{row['rel']}:{row['line']} is {lines[row['line'] - 1]!r}; Fix: update ANCHOR_SPEC in scripts/gen_docs.py")
    test_file, _, name = row["test"].partition("::")
    assert f"def {name}(" in (ROOT / test_file).read_text(encoding="utf-8"), row["test"]


def test_every_doc_has_the_identical_table():
    want = gen_docs.block_anchors(ROWS).strip()
    for doc in gen_docs.ANCHOR_DOCS:
        found = BLOCK.findall((ROOT / doc).read_text(encoding="utf-8"))
        assert len(found) == 1, f"{doc}: expected one gen:anchors block, got {len(found)}"
        assert found[0].strip() == want, f"{doc}: anchor block drifted; Fix: python scripts/gen_docs.py"


def test_no_disagreeing_anchor_outside_the_table():
    allowed = {}
    for r in ROWS:
        allowed.setdefault(Path(r["rel"]).name, set()).add(r["line"])
    names = "|".join(re.escape(n) for n in allowed)
    # file.py:12, file.py:12-15, file.py:12, 40 ; plus bare `:12` cells following a file anchor
    pat = re.compile(rf"({names}):(\d+(?:\s*-\s*\d+)?(?:,\s*\d+(?:\s*-\s*\d+)?)*)")
    bad = []
    for doc in gen_docs.ANCHOR_DOCS:
        text = BLOCK.sub("", (ROOT / doc).read_text(encoding="utf-8"))
        for m in pat.finditer(text):
            nums = [int(x) for x in re.findall(r"\d+", m.group(2))]
            if any(n not in allowed[m.group(1)] for n in nums):
                bad.append(f"{doc}: {m.group(0)}")
        for line in text.splitlines():
            if re.search(rf"({names})", line) and re.search(r"`:\d+`", line):
                bad.append(f"{doc}: bare anchor in {line[:80]!r}")
    assert bad == [], "hand anchors disagree with the generated table:\n" + "\n".join(bad)
