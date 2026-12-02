"""Zip limits of the deployment file (D-0972, D-0973, D-1004): the defaults, the bundle import, the export warning, a bad value.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_zip_limits.py -q
"""
# @deps
# provides: test:zip_limits
# consumes: app/modules/session_manager.py, app/modules/bundle_importer.py, app/tests/test_bundle_importer.py
# @end_deps
import io
import zipfile

import pytest

from app.modules.bundle_importer import BundleImportError, import_bundle
from app.modules.session_manager import (SessionImportLimits, SessionImportRefused, SessionManager,
                                         export_size_warning, session_import_limits_from)
from app.tests.test_bundle_importer import _build_bundle, _fresh_bootloader

MB = 1024 * 1024


def test_defaults_are_500_mb_and_2_gb():
    limits = SessionImportLimits.default()
    assert limits.max_zip_bytes == 500 * MB and limits.max_unpacked_bytes == 2048 * MB


def test_deployment_value_overrides_default():
    limits = session_import_limits_from({"session_import": {"max_zip_mb": 5}}, "dep.yaml")
    assert limits.max_zip_bytes == 5 * MB and limits.max_unpacked_bytes == 2048 * MB


@pytest.mark.parametrize("bad", [0, -3, "big", True, None])
def test_bad_value_refused_in_plain_words(bad):
    with pytest.raises(ValueError, match=r"session_import\.max_unpacked_mb in the deployment file dep\.yaml must be a number"):
        session_import_limits_from({"session_import": {"max_unpacked_mb": bad}}, "dep.yaml")


def test_bundle_over_zip_limit_is_refused(tmp_path):
    zb, _run, _orig = _build_bundle(tmp_path)
    assert len(zb) > 1000
    small = SessionImportLimits(max_zip_bytes=1000, max_unpacked_bytes=10**9, where="session_import.max_zip_mb in the deployment file x.yaml")
    with pytest.raises(BundleImportError, match=r"limit for an imported bundle zip.*session_import\.max_zip_mb"):
        import_bundle(zb, bootloader=_fresh_bootloader(tmp_path), limits=small)
    assert not list(tmp_path.rglob("*_imported_*"))     # nothing written
    result = import_bundle(zb, bootloader=_fresh_bootloader(tmp_path), limits=SessionImportLimits.default())   # the default accepts it
    assert result.imported_recipe_path.exists()


def _bomb(prefix: str = "") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(prefix + "effective_run.yaml", "x: 1\n")
        zf.writestr(prefix + "pad.bin", b"\0" * (5 * MB))       # a few KB zipped, 5 MB unpacked
    return buf.getvalue()


def test_bundle_unpacked_limit_refuses_small_zip(tmp_path):
    data = _bomb()
    assert len(data) < 50_000
    limits = SessionImportLimits(max_zip_bytes=10**9, max_unpacked_bytes=2 * MB, where="session_import.max_unpacked_mb in the deployment file x.yaml")
    with pytest.raises(BundleImportError, match=r"would unpack to.*session_import\.max_unpacked_mb"):
        import_bundle(data, bootloader=_fresh_bootloader(tmp_path), limits=limits)


def test_session_unpacked_limit_refuses_small_zip(tmp_path):
    limits = SessionImportLimits(max_zip_bytes=10**9, max_unpacked_bytes=2 * MB, where="the test")
    mgr = SessionManager.__new__(SessionManager)
    mgr.writable = True
    with pytest.raises(SessionImportRefused, match="would unpack to"):
        mgr.import_session_zip(_bomb("s_20260101T000000_abc123/"), limits=limits)


def test_export_warning_above_limit_only():
    limits = SessionImportLimits(max_zip_bytes=1000, max_unpacked_bytes=10**9, where="session_import.max_zip_mb in dep.yaml")
    assert export_size_warning(1000, limits) is None
    line = export_size_warning(1001, limits)
    assert line and "session_import.max_zip_mb" in line and "1001" in line
