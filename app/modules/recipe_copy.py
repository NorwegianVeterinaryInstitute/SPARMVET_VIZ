"""The session's copy of a template: ONE flat recipe file, made once when the template is imported into a session, and the run of a view on it (slice W2 of
`.claude/design/session_workspace.md`; D-0954, D-0975, D-0977, D-0999, D-1002, D-0960, D-0721, D-0722).

What the HOME user needs: the recipes HOME lists are templates. Choosing one opens a SESSION, and the session works on its own copy of the template, made at that moment. A later edit of
the template does not change the session's rows, plots or export (D-0954); the same template chosen on the same data files reopens the same session and its copy (D-0999).

How it works:
- `import_template` resolves the template once (the loader reads every `!include`) and writes it as one flat file with the ONE writer the export uses (`flat_recipe`, D-0975). The text is
  kept in the app's store `data_hashed/` under the hash of its content (`keep`); the session's register points to it (`recipe_copy`). The same content kept by two sessions is one file;
  it is deleted only when no session refers to it (D-0722).
- `CopyOpener` is what `DataOrchestrator.recipe_file` asks when a view has no run for a recipe yet: it reads the data files the template names (the per-session mapping of the view
  included), finds the session of this template on this exact set of main data (read only; D-0999), and runs the view on THAT session's copy; with no such session it imports the
  template now (a new session: its register is written by HOME's sync with this copy). Nothing reads the template again for that session.
- A view runs a copy through a file `<app folder>/recipe_copies/<hash>/<recipe id>.yaml` written from the text (`RecipeRun.ensure`): the app knows a recipe by its file name (ADR-092,
  the data check reads the id from it), so the run file is named by the id; the folder is named by the hash of the copy so that two copies of one id never meet. It is derived data:
  made again from the text when it is missing, and the folders are removed at the start of the app (`clean_copies`). No `!include` and no folder of included files: the copy is flat.
- The copy is checked like any recipe (structure and data, ADR-107) before anything is built from it, at every opening (D-1002): `Bootloader.copy_gate` and `data_status` on the run file.
- A copy that is gone or changed outside the app is never used and never replaced by the template: the opener raises `CopyError` with the plain reason (D-0960), HOME says it, and
  nothing is built.

NOT here (later slices): the notice when the template changed and "Start a new session on the new template" (W7, D-0979); data imported into the session (W4).

PROVISIONAL (the builder's, the owner has not seen them): the store suffix `.recipe.yaml`, the record's field names, the run folder name, every sentence.

Pure: no Shiny. Consumed by: app/modules/orchestrator.py (recipe_file asks the opener), app/src/server.py (makes the opener), app/modules/session_manager.py (the record in a new
register), app/handlers/session_handlers.py (Restore), app/handlers/home_theater.py (the sync), app/handlers/export_handlers.py (the record in the export),
app/handlers/recipe_run_handlers.py (the line of HOME), app/modules/bundle_importer.py (a bundle's recipe is imported the same way), app/src/bootloader.py (clean_copies at start).
If deleted: a session cannot keep its template, and every view runs the template file on disk.

# @deps
# provides: class:FlatCopy, class:RecipeRun, class:CopyOpener, exception:CopyError, exception:SeveralSessions, exception:SessionOtherVersion, exception:TemplateUnreadable, function:import_template, function:template_file, function:keep, function:read_kept, function:run_on, function:clean_copies, function:run_banner_words, function:run_record, function:recipe_run_words, function:recipe_sha256_of, constant:COPIES_FOLDER_KEY
# consumes: app/modules/flat_recipe.py (flat_recipe_of, recipe_text: the one-file writer), app/modules/data_store.py (put_bytes, path_of, sha256_of, RECIPE_SUFFIX), app/modules/cache_keys.py (load_data_analysis_recipe, fileset_hash_of, dataset_file_hashes), app/modules/session_register.py (copy_record, imported_without, now_iso), app/modules/error_notice.py (notice)
# consumed_by: app/modules/orchestrator.py, app/src/server.py, app/modules/session_manager.py, app/handlers/session_handlers.py, app/handlers/home_theater.py, app/handlers/export_handlers.py, app/handlers/recipe_run_handlers.py, app/modules/bundle_importer.py, app/src/bootloader.py, app/tests/test_session_flat_copy.py
# doc: .claude/design/session_workspace.md (W2), .claude/design/session_register.md, .claude/knowledge/decision_ledger.md (D-0954, D-0975, D-0977, D-0999, D-1002, D-0960)
# @end_deps
"""
from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

import yaml

from app.modules import data_store
from app.modules.cache_keys import dataset_file_hashes, fileset_hash_of, load_data_analysis_recipe
from app.modules.flat_recipe import flat_recipe_of, recipe_text

COPIES_FOLDER_KEY = "recipe_copies"      # the key of the folder of the run files in `app_root.FOLDERS`
COPY_SUFFIX = data_store.RECIPE_SUFFIX


class CopyError(ValueError):
    """The session's copy of a template cannot be made, read or trusted; the message is the plain reason."""


class TemplateUnreadable(CopyError):
    """The TEMPLATE cannot be read now (a missing include, a YAML error), before any copy exists: the fault is the template's, not a session's, so the remedy is to fix the template."""


class SessionOtherVersion(CopyError):
    """The stored session of this template on this data was made with another app, polars or plotnine version (W8; D-0961): HOME runs nothing for it; the user deletes it (D-0962)."""


class SeveralSessions(CopyError):
    """More than one stored session holds this template on this exact set of main data, so the app does not know which copy to run (D-0999, an error state): it is one kind of
    "this session cannot run", so every caller that handles an unusable copy handles it; the message names the sessions so that the user can tell them apart."""


def recipe_sha256_of(recipe_id: str, content_sha256: str) -> str:
    """The recipe hash of a flat copy: the hash the loader gives its run file `<recipe id>.yaml` (a file set of one file, `cache_keys.fileset_hash_of`), so the register, the keys of the
    view and the saves record one number for the copy."""
    return fileset_hash_of([(f"{recipe_id}.yaml", content_sha256)])


@dataclass(frozen=True)
class FlatCopy:
    """The text of a session's flat copy of the template `recipe_id`."""
    recipe_id: str
    text: str

    @property
    def content_sha256(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()

    @property
    def sha256(self) -> str:
        return recipe_sha256_of(self.recipe_id, self.content_sha256)

    @property
    def raw(self) -> dict:
        """The recipe dictionary of the copy (plain YAML: a flat copy has no `!include`)."""
        return yaml.safe_load(self.text) or {}


def import_template(path: Path, recipe_id: str | None = None) -> FlatCopy:
    """The template at `path` resolved ONCE and written as one flat file (`flat_recipe`, the export's writer). Raises `CopyError` in plain words when it cannot be loaded."""
    path = Path(path)
    try:
        loaded = load_data_analysis_recipe(path)
    except Exception as exc:      # noqa: BLE001 - the reason is the engine's own, told plainly
        raise TemplateUnreadable(f"the template {path.name} cannot be read now ({exc})") from exc
    return FlatCopy(recipe_id=recipe_id or path.stem, text=recipe_text(flat_recipe_of(loaded.raw)))


def template_file(orchestrator, recipe_id: str) -> Path:
    """The template on disk of a recipe, for the notice of a changed template to compare with the session's copy (W7). Here, with the opener, because only `recipe_copy` may ask the orchestrator for the
    template (`test_recipe_file_authority.py`)."""
    return orchestrator.recipe_disk_file(recipe_id)


def template_files(path: Path) -> tuple[str, ...]:
    """The files a template is made of (itself and every file it includes), as the loader read them: what the notice of a changed template dates (W7). Raises `CopyError` in plain words
    when the template cannot be loaded."""
    try:
        return tuple(load_data_analysis_recipe(Path(path)).files)
    except Exception as exc:      # noqa: BLE001 - the reason is the engine's own, told plainly
        raise CopyError(f"the template {Path(path).name} cannot be read now ({exc})") from exc


def keep(store_root: Path, copy: FlatCopy, now: str, label: str | None = None) -> dict:
    """Keep `copy` in the store and return the record the register holds: `{recipe_id, sha256 (the recipe hash), content_sha256 (its name in the store), store_path, stored,
    original_name (the words the index and the deletion use), taken_at, label}`. The file is written once whatever the number of sessions (`data_store.put_bytes`). Raises OSError
    when the store cannot be written."""
    stored, _new = data_store.put_bytes(store_root, copy.text.encode("utf-8"), COPY_SUFFIX, name=f"template {copy.recipe_id}")
    return {"recipe_id": copy.recipe_id, "sha256": copy.sha256, "content_sha256": stored.sha256, "store_path": stored.rel, "stored": True,
            "original_name": f"the template {copy.recipe_id} as taken on {now[:10]}", "taken_at": now, "label": label or copy.recipe_id}


def unsaved_record(copy: FlatCopy, now: str, label: str | None = None) -> dict:
    """The record of a copy the app could not keep in its store (the user folder cannot be written: no session is saved either, D-0581). The view still runs on the flat copy."""
    return {"recipe_id": copy.recipe_id, "sha256": copy.sha256, "content_sha256": copy.content_sha256, "store_path": None, "stored": False,
            "original_name": f"the template {copy.recipe_id} as taken on {now[:10]} (not kept: the user folder cannot be written)", "taken_at": now, "label": label or copy.recipe_id}


def read_kept(store_root: Path, record: Mapping | None, imported_without: Mapping | None = None) -> FlatCopy:
    """The copy a record points to, checked: the record is there, the file is there, its content is the hash recorded when it was kept, and it holds the recipe id of the record.
    Raises `CopyError` with the plain reason otherwise; nothing is used from a copy that fails any check (D-0960). `imported_without`: the copies a session zip did not carry (S10)."""
    if not record:
        raise CopyError("this session has no copy of its template")
    try:
        path = data_store.path_of(store_root, record.get("store_path"))
    except ValueError as exc:
        raise CopyError(f"its record names a place outside the app's data folder ({exc})") from exc
    if not path.is_file():
        if record.get("content_sha256") in (imported_without or {}):
            raise CopyError("this session was imported from a session zip, and the zip did not carry the session's copy of its template")
        raise CopyError("the session's copy of its template is no longer in the app's data folder (it was deleted outside the app)")
    if data_store.sha256_of(path) != record.get("content_sha256"):
        raise CopyError("the session's copy of its template was changed outside the app and is no longer the one that was kept")
    try:
        copy = FlatCopy(recipe_id=str(record.get("recipe_id") or ""), text=path.read_bytes().decode("utf-8"))
        held = copy.raw
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise CopyError(f"the session's copy of its template cannot be read ({exc})") from exc
    if not isinstance(held, dict) or str(held.get("id")) != copy.recipe_id or copy.sha256 != record.get("sha256"):
        raise CopyError("the session's copy of its template is not the recipe its record names")
    return copy


@dataclass(frozen=True)
class RecipeRun:
    """A view that runs the session's flat copy of a template. `path` is the run file `recipe_file` returns; `sha256` the recipe hash of the copy; `session_id` the session it belongs
    to ("" while the register of a new session is not written yet); `record` the register's record of the copy."""
    recipe_id: str
    sha256: str
    content_sha256: str
    path: Path
    text: str = field(repr=False)
    taken_at: str = ""
    label: str = ""
    session_id: str = ""
    record: Mapping = field(default_factory=dict, compare=False)

    def ensure(self) -> Path:
        """The run file, written again from the text when it is missing or not the copy (the folders are removed at the start of the app)."""
        data = self.text.encode("utf-8")
        try:
            if self.path.is_file() and self.path.read_bytes() == data:
                return self.path
        except OSError:
            pass
        _write(self.path, data)
        return self.path


def _write(target: Path, data: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    tmp.write_bytes(data)
    os.replace(tmp, target)


_FALLBACK_ROOT: dict = {}


def _run_root(copies_root: Path) -> Path:
    """The folder of the run files: the app folder's `recipe_copies`, or a folder of this process when the user folder cannot be written (D-0581: the session is not saved then;
    the view still runs on its flat copy, never on the template)."""
    root = Path(copies_root)
    try:
        root.mkdir(parents=True, exist_ok=True)
        probe = root / f".probe.{os.getpid()}"
        probe.write_text("x")
        probe.unlink()
        return root
    except OSError:
        if "root" not in _FALLBACK_ROOT:
            _FALLBACK_ROOT["root"] = Path(tempfile.mkdtemp(prefix="sparmvet_recipe_copies_"))
        return _FALLBACK_ROOT["root"]


def run_on(copies_root: Path, copy: FlatCopy, record: Mapping, session_id: str = "") -> RecipeRun:
    """The run of a view on `copy`: its run file is written now."""
    path = _run_root(copies_root) / copy.content_sha256[:24] / f"{copy.recipe_id}.yaml"
    run = RecipeRun(recipe_id=copy.recipe_id, sha256=copy.sha256, content_sha256=copy.content_sha256, path=path, text=copy.text,
                    taken_at=str(record.get("taken_at") or ""), label=str(record.get("label") or copy.recipe_id), session_id=session_id or "", record=dict(record))
    run.ensure()
    return run


def _label_of(copy: FlatCopy) -> str:
    info = copy.raw.get("info") if isinstance(copy.raw, dict) else None
    return str((info or {}).get("ui_label") or copy.recipe_id) if isinstance(info, dict) else copy.recipe_id


class CopyOpener:
    """Opens the session's copy of a template for a view (`DataOrchestrator.recipe_file` calls it when the view has no run for the recipe). `session_manager` gives the sessions
    folder and the store; None (no sessions in this context) still imports the template as a flat copy, kept nowhere but in the run folder."""

    def __init__(self, session_manager=None, copies_root: Path | None = None):
        self.session_manager = session_manager
        self.copies_root = Path(copies_root) if copies_root is not None else (Path(session_manager.recipe_copies_root) if session_manager is not None else Path(tempfile.gettempdir()) / "sparmvet_recipe_copies")

    def __call__(self, orchestrator, recipe_id: str) -> RecipeRun:
        from app.modules import session_register as sr
        template = orchestrator.recipe_disk_file(recipe_id)
        fresh = import_template(template, recipe_id)
        sm = self.session_manager
        register = None
        if sm is not None and getattr(sm, "writable", False):
            files = orchestrator.source_files_of_raw(recipe_id, fresh.raw)
            hashes = dataset_file_hashes(files) if files else {}
            described = {t: {"path": str(p), "sha256": hashes[t]} for t, p in files.items()}
            from app.modules.session_manager import DuplicateSessions
            try:
                register = sm.find_session(recipe_id, described)       # read only; D-0999: the template and the exact set of main data files
            except DuplicateSessions as exc:
                raise SeveralSessions(str(exc)) from exc
        if register is not None:
            refusal = sm.version_refusal_of(register)
            if refusal:
                raise SessionOtherVersion(refusal)
            record = sr.copy_record(register)
            copy = read_kept(sm.store_root, record, sr.imported_without(register))
            return run_on(self.copies_root, copy, record, register["session_id"])
        now = sr.now_iso()
        label = _label_of(fresh)
        record = None
        if sm is not None and getattr(sm, "writable", False):
            try:
                record = keep(sm.store_root, fresh, now, label)
            except OSError:
                record = None
        return run_on(self.copies_root, fresh, record or unsaved_record(fresh, now, label))


def clean_copies(copies_root: Path) -> list[str]:
    """Remove the run folders written by an earlier run of the app (derived data, made again from the store when needed); returns the names removed."""
    root = Path(copies_root)
    removed: list[str] = []
    if not root.is_dir():
        return removed
    for child in sorted(root.iterdir()):
        if child.is_dir():
            shutil.rmtree(child, ignore_errors=True)
            removed.append(child.name)
    return removed


def run_banner_words(run: RecipeRun) -> str:
    """The plain sentence HOME shows above the theater: the session runs on its copy of the template (PROVISIONAL words, from the design page)."""
    return (f"This session runs on its copy of the template '{run.label}' (taken {run.taken_at[:10] or 'on an unknown day'}). "
            "An edit of the template file does not change this session's tables, plots or export.")


def run_record(run: RecipeRun | None, recipe_id: str, view_sha256: str) -> dict:
    """The record of which recipe the figures ran on, for the export (`effective_run.yaml` and the texts): always written."""
    if run is None:
        return {"recipe_id": recipe_id, "ran_on": "the recipe file", "recipe_sha256": view_sha256}
    return {"recipe_id": recipe_id, "ran_on": "the session's copy of the template", "recipe_sha256": run.sha256, "copy_content_sha256": run.content_sha256,
            "taken_on": run.taken_at, "session_id": run.session_id}


def recipe_run_words(record: Mapping) -> str:
    """The one plain sentence of an export about the recipe the figures ran on (`run_record`'s dictionary): README.txt and report.qmd say it in every bundle."""
    if record.get("ran_on") != "the session's copy of the template":
        return f"the recipe file (hash {str(record.get('recipe_sha256') or 'not known')[:12]})"
    return (f"the session's copy of the template '{record.get('recipe_id')}', one flat file taken on {str(record.get('taken_on') or 'an unknown day')[:10]} "
            f"(hash {str(record.get('recipe_sha256'))[:12]}); an edit of the template after that day is not in these figures")
