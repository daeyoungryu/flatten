from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("body", "want_exit", "want_calls"),
    [
        ("def main(item):\n    return item.value()\n", 0, ["item.value"]),
        ("count = 1\n", 0, []),
        ("def broken(:\n", 1, []),
    ],
)
def test_public_analyze_does_not_execute_or_modify_input(
    tmp_path: Path, body: str, want_exit: int, want_calls: list[str]
) -> None:
    source = tmp_path / "sample.py"
    source.write_text(
        "from pathlib import Path\nPath('executed.txt').write_text('unexpected')\n"
        + body,
        encoding="utf-8",
    )
    original = source.read_bytes()
    result = subprocess.run(
        [sys.executable, "-m", "flatten", "analyze", str(source), "--json"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == want_exit
    assert source.read_bytes() == original
    assert not (tmp_path / "executed.txt").exists()

    if want_exit:
        assert result.stderr
        assert not result.stdout.strip()
    else:
        report = json.loads(result.stdout)
        assert report["errors"] == []
        assert [
            entry["qualified_name"]
            for entry in report["call_sites"]
            if entry["receiver_expr"] == "item"
        ] == want_calls


def test_documented_example_has_one_call_with_a_location() -> None:
    example = Path(__file__).resolve().parents[1] / "examples" / "simple_closed_single.py"
    result = subprocess.run(
        [sys.executable, "-m", "flatten", "analyze", str(example), "--json"],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    (site,) = report["call_sites"]
    assert site["qualified_name"] == "worker.run"
    assert site["line"] >= 1 and site["column"] >= 0
