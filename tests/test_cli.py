import json
from pathlib import Path

import pytest

from order_flattener.cli import main

SAMPLE = Path(__file__).parent.parent / "data" / "order.json"


def test_writes_rows_with_money_as_strings(tmp_path: Path) -> None:
    out = tmp_path / "out.json"
    assert main([str(SAMPLE), str(out)]) == 0
    rows = json.loads(out.read_text(encoding="utf-8"))
    assert len(rows) == 2
    assert rows[1]["line_total"] == "630.45"
    assert rows[1]["qty"] == 1


def test_wrong_argument_count(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 1
    assert "Usage" in capsys.readouterr().err


def test_missing_input_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(tmp_path / "nope.json"), str(tmp_path / "out.json")]) == 1
    assert capsys.readouterr().err != ""


def test_invalid_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert main([str(bad), str(tmp_path / "out.json")]) == 1
    assert capsys.readouterr().err != ""


def test_order_error_is_reported(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"orderId": "X"}', encoding="utf-8")
    assert main([str(bad), str(tmp_path / "out.json")]) == 1
    assert "Traceback" not in capsys.readouterr().err
