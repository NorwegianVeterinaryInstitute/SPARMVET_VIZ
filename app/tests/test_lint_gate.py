"""The lint gate: ruff.toml (real-bug rules only) must report nothing on libs and app.

Why a test: the config is only a file; without this test nothing runs it and a new
undefined name, an over-wide pytest.raises(Exception) or a late-binding closure could
enter unseen (ledger D-0736, stage 1). The binary is the one of the interpreter's venv.
Rules and exemptions are explained in .claude/knowledge/test_quality_register.md.
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "ruff.toml"


def _ruff() -> str:
    binary = Path(sys.executable).parent / "ruff"
    if not binary.exists():
        pytest.fail(
            f"The linter is missing ({binary}). The gate must not disappear silently: "
            "install it with `uv pip install ruff` into ./.venv."
        )
    return str(binary)


def _run(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [_ruff(), "check", "--no-cache", "--config", str(CONFIG), *args],
        cwd=cwd, capture_output=True, text=True, check=False,
    )


def test_libs_and_app_have_no_real_bug_findings():
    result = _run(["libs", "app"], ROOT)
    assert result.returncode == 0, "ruff reported findings:\n" + result.stdout + result.stderr


def test_the_gate_can_fail(tmp_path):
    bad = tmp_path / "bad_sample.py"
    bad.write_text(
        "import pytest\n\n"
        "def test_x():\n"
        "    with pytest.raises(Exception):\n"
        "        pass\n"
        "    return undefined_name_here\n"
    )
    result = _run([str(bad)], tmp_path)
    assert result.returncode != 0
    assert "B017" in result.stdout
    assert "F821" in result.stdout
