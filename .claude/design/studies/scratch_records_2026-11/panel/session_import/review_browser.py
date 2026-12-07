"""Reviewer scratch: real-app check of session export and import (not part of the repo)."""
import hashlib, io, json, os, time, zipfile
from pathlib import Path
import pytest
from playwright.sync_api import Page, expect
from app.tests.conftest import shiny_app, browser, page, _app_runs_this_checkouts_sources  # noqa
from app.tests.test_shiny_smoke import (_load_data_analysis_recipe, _navigate_to_mlst_plot, _open_filters_panel,
                                        _wait_for_fb_col_option, _wait_shiny)
OUT = Path(os.environ["REVIEW_OUT"])

def snap(root):
    d = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            d[str(p.relative_to(root))] = (p.stat().st_mtime_ns, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()[:10])
    return d

def add_row(page, op, val):
    page.locator("#fb_col").select_option("year"); _wait_shiny(page)
    page.locator("#fb_op").select_option(op); _wait_shiny(page)
    page.locator("#fb_value").fill(val); page.wait_for_timeout(300)
    page.locator("#filter_add_row").click(); _wait_shiny(page)

def modal_text(page):
    expect(page.locator(".modal-content")).to_be_visible(timeout=15000)
    return page.locator(".modal-content").inner_text()

def test_review(page: Page, shiny_app):
    from app.modules.session_manager import SessionManager
    from app.src.bootloader import bootloader
    sm = SessionManager(bootloader.get_location("user_data"))
    root = sm.root
    log = {}
    try:
        _body(page, shiny_app, sm, root, log)
    finally:
        (OUT/'browser_log.json').write_text(json.dumps(log, indent=1, default=str))

def _body(page, shiny_app, sm, root, log):
    assert not any(root.iterdir()), "store not empty at start"
    _load_data_analysis_recipe(page, shiny_app.url)
    _open_filters_panel(page); _navigate_to_mlst_plot(page)
    page.locator("#tier_toggle input[value=T3]").check(force=True); _wait_shiny(page)
    _wait_for_fb_col_option(page, "year")
    add_row(page, "gt", "2000"); add_row(page, "lt", "2030")
    page.locator("#filter_send_to_audit").click()
    expect(page.locator("#propagation_confirm")).to_be_visible(timeout=10000)
    page.locator("#propagation_confirm").click(); _wait_shiny(page)
    expect(page.locator('input[id^="t3_reason_"]')).to_have_count(2, timeout=15000)
    for i in range(2):
        b = page.locator('input[id^="t3_reason_"]').nth(i); b.fill(f"review reason {i}"); b.press("Tab")
    apply = page.locator("#btn_apply").first
    expect(apply).to_have_text("Apply", timeout=15000)
    page.eval_on_selector("#btn_apply", "e => e.click()"); _wait_shiny(page)
    page.wait_for_timeout(2500)
    page.locator("#nav_accordion").get_by_text("Session Management").first.click(); _wait_shiny(page)
    page.wait_for_selector("#session_export_active", timeout=15000)
    # 1 export
    with page.expect_download(timeout=30000) as dl:
        page.locator("#session_export_active").click()
    zp = OUT / "exported_session.zip"; dl.value.save_as(str(zp))
    z = zipfile.ZipFile(zp)
    log["export"] = {"zip_bytes": zp.stat().st_size, "unpacked": sum(i.file_size for i in z.infolist()),
                    "files": [(i.filename, i.file_size) for i in z.infolist()]}
    keys = [p.name for p in root.iterdir()]
    log["store_after_export"] = keys
    key = [k for k in keys if list((root/k).glob("t3_*.json"))][0]
    log["active_key"]=key
    # seed a sibling session
    sib = "sibling:key0000"; sm.write_assembly_ghost(sib, "sibling", "a"*64, "b"*64, {}, {})
    log["other_app_made_sessions"]=[k for k in keys if k!=key]
    before_dialog = snap(root)
    # 2 upload, key exists
    page.locator("input#session_import_upload").set_input_files(str(zp))
    text = modal_text(page)
    log["dialog_text"] = text
    after_dialog = snap(root)
    log["dialog_wrote_nothing"] = (before_dialog == after_dialog)
    log["hidden_dirs_during_dialog"] = [p.name for p in root.iterdir() if p.name.startswith(".")]
    page.locator("#session_import_cancel").click(); _wait_shiny(page); page.wait_for_timeout(1000)
    log["cancel_store_identical"] = (snap(root) == before_dialog)
    log["after_cancel_listing"] = sorted(p.name for p in root.iterdir())
    # keep both
    page.locator("input#session_import_upload").set_input_files(str(zp)); modal_text(page)
    page.locator("#session_import_keep").click(); _wait_shiny(page); page.wait_for_timeout(2500)
    listing = sorted(p.name for p in root.iterdir()); log["after_keep_both"] = listing
    copies = [n for n in listing if "~imported-" in n]
    assert copies
    copy = copies[0]
    log["copy_assembly_label"] = json.loads((root/copy/"assembly.json").read_text()).get("label")
    log["copy_files"] = sorted(p.name for p in (root/copy).iterdir())
    log["orig_unchanged_after_keep"] = all(snap(root).get(k) == before_dialog.get(k) for k in before_dialog)
    log["cards_visible_notice"] = page.locator(".shiny-notification").all_inner_texts()
    # session cards
    page.wait_for_timeout(1500)
    page.screenshot(path=str(OUT/"after_keep.png"))
    log["panel_text_after_keep"] = page.locator("#session_management_ui").inner_text() if page.locator("#session_management_ui").count() else "NO #session_management_ui"
    log["notices_now"] = page.locator(".shiny-notification").all_inner_texts()
    import shutil as _sh
    ids = page.evaluate("() => [...document.querySelectorAll('[id^=session_restore_]')].map(e=>e.id)")
    log["restore_button_ids"] = ids
    # panel groups open?
    grp = page.locator("#session_groups_accordion .accordion-button")
    for i in range(grp.count()):
        if "collapsed" in (grp.nth(i).get_attribute("class") or ""): grp.nth(i).click(); page.wait_for_timeout(300)
    safe = copy.replace(":", "_")
    btn = page.locator(f'[id="session_restore_{safe}"]')
    log["copy_restore_visible"] = btn.count()
    if btn.count():
        btn.click(); _wait_shiny(page); page.wait_for_timeout(2500)
        log["restore_copy_notices"] = page.locator(".shiny-notification").all_inner_texts()
    # export of the copy (code path)
    zc = sm.export_session_zip(copy)
    log["copy_export_names"] = zipfile.ZipFile(io.BytesIO(zc)).namelist()
    (OUT/"copy_export.zip").write_bytes(zc)
    # delete the copy
    d = page.locator(f'[id="session_delete_{safe}"]')
    log["copy_delete_visible"] = d.count()
    if d.count():
        d.click(); _wait_shiny(page); page.wait_for_timeout(2000)
    log["after_delete_copy"] = sorted(p.name for p in root.iterdir())
    sm.delete_session(copy)
    page.reload(); _load_data_analysis_recipe(page, shiny_app.url)
    page.locator("#nav_accordion").get_by_text("Session Management").first.click(); _wait_shiny(page)
    page.wait_for_selector("#session_import_upload", state="attached", timeout=20000)
    log["after_reload_ok"] = True
    # replace
    pre = snap(root)
    page.locator("input#session_import_upload").set_input_files(str(zp)); modal_text(page)
    page.locator("#session_import_replace").click(); _wait_shiny(page); page.wait_for_timeout(2500)
    post = snap(root)
    log["replace_changed"] = sorted(k for k in post if post[k] != pre.get(k))
    log["replace_sibling_same"] = all(post[k] == pre[k] for k in pre if k.startswith("sibling"))
    log["replace_listing"] = sorted(p.name for p in root.iterdir())
    log["replace_notices"] = page.locator(".shiny-notification").all_inner_texts()
    # clean
    import shutil
    for p in list(root.iterdir()): shutil.rmtree(p, ignore_errors=True)
    (OUT/"browser_log.json").write_text(json.dumps(log, indent=1, default=str))
