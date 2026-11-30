from pathlib import Path
from csv_ref.check import audit

EX = Path(__file__).resolve().parents[1] / "examples"


def test_clean():
    findings, summary = audit(EX / "lines-clean.csv", EX / "orders-clean.csv")
    assert findings == []
    assert summary["child_rows"] == 3
    assert summary["parent_keys"] == 2


def test_messy():
    findings, _ = audit(EX / "lines.csv", EX / "orders.csv")
    codes = {f.code for f in findings}
    assert "orphan" in codes
    assert "empty-child-key" in codes
    assert "unused-parent" in codes
    orphans = [f for f in findings if f.code == "orphan"]
    assert orphans[0].key == "SO-109"
