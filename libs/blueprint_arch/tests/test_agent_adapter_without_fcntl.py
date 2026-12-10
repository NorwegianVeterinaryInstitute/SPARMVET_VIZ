"""The agent adapter module imports where there is no `fcntl` (Windows), and the file-lock agent says plainly that it is not available there.

The app imports `DisabledAdapter` at start even when BLUEPRINT is off, so an unguarded `import fcntl` stopped the whole app on Windows (portable release).
Run: PYTHONPATH=. ./.venv/bin/python -m pytest libs/blueprint_arch/tests/test_agent_adapter_without_fcntl.py -q
"""
import subprocess
import sys
import textwrap
from pathlib import Path

SRC = str(Path(__file__).resolve().parents[1] / "src")

SCRIPT = textwrap.dedent("""
    sys.modules["fcntl"] = None          # `import fcntl` now raises ImportError, as on Windows
    from blueprint_arch import agent_adapter as a
    assert a.fcntl is None
    adapter = a.make_adapter("claude_cli", __import__("pathlib").Path("."))
    assert isinstance(adapter, a.DisabledAdapter), adapter
    print(adapter.reason if hasattr(adapter, "reason") else vars(adapter))
""")


def _run(script):
    """A clean child interpreter (-I) that gets the worktree's source folder by sys.path, so it never imports an installed copy."""
    return subprocess.run([sys.executable, "-I", "-c", f"SRC = {SRC!r}\nimport sys\nsys.path.insert(0, SRC)\n" + script], capture_output=True, text=True, timeout=60)


def test_the_module_imports_and_the_cli_agent_is_disabled_without_fcntl():
    result = _run(SCRIPT)
    assert result.returncode == 0, result.stderr
    assert "POSIX" in result.stdout


def test_the_module_still_has_the_lock_where_fcntl_exists():
    result = _run("from blueprint_arch import agent_adapter as a\nassert a.fcntl is not None\n")
    assert result.returncode == 0, result.stderr
