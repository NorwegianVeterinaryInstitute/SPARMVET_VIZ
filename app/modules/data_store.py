"""The app's own store of uploaded data files, `SPARMVET-VIZ_APP/data_hashed/` (session register slice S5; D-0720, D-0744, D-0722, D-0729, D-0746).

What the HOME user needs: an uploaded file is KEPT by the app, so that a session can be opened again on the data it was made on, and the user's own files are never
replaced or deleted (D-0720). At upload (Data Import, after its check) each accepted file is COPIED here under the hash of its content, taken ONCE at that moment
(D-0744: there is no hash check at every read; the integrity of the file system is the deployment's job). The same bytes are kept once, whatever the number of
sessions that use them. A session's register records, per table, the hash and the place of its stored copy (`store_path`); the data a session reads are named by
`SessionFile` (the per-session mapping the orchestrator consults, `DataOrchestrator.locate_dataset_file`).

A stored file is deleted ONLY when no session refers to it any more, which is when the user deletes the session (D-0722): `files_only_used_by` names them (with
size and date) for the confirmation, `remove_unreferenced` deletes them. The index `INDEX.md` is for a person who opens the folder; it is NEVER the truth (the
registers are) and is rebuilt from the registers. The app never changes a permission (D-0729): a stored file deleted by hand is told plainly where it is needed.

PROVISIONAL (the builder's, the owner has not seen them): the folder name `data_hashed`, the layout `<sha[:2]>/<sha><suffix>`, the field name `store_path`, the
wording of the README, of the index and of every sentence.

Pure: no Shiny. Consumed by: app/modules/data_import_check.py (put), app/modules/orchestrator.py (SessionFile), app/modules/session_manager.py (references,
deletion, the check at Restore), app/handlers/session_handlers.py, app/handlers/data_import_handlers.py. If deleted: an upload cannot be kept and no session can
read its data again.
"""
from __future__ import annotations

# @deps
# provides: function:session_files_of_register (S7: the metadata version a Restore reads), class:SessionFile, function:session_intake, function:put, function:put_bytes, function:path_of, function:stored_rel, function:references, function:files_only_used_by, function:remove_unreferenced, function:write_index, function:session_files_of_register, function:stored_data_problem, constant:STORE_README_TEXT
# consumes: app/modules/session_register.py (read_register, REGISTER_FILE, current_metadata, file_words)
# consumed_by: app/modules/orchestrator.py, app/modules/data_import_check.py, app/modules/session_manager.py, app/handlers/session_handlers.py, app/handlers/data_import_handlers.py, app/tests/test_data_store.py
# doc: .claude/design/session_register.md#5, .claude/knowledge/decision_ledger.md (D-0720, D-0722, D-0744, D-0746)
# @end_deps

import hashlib
import os
import shutil
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Mapping

INDEX_NAME = "INDEX.md"
RECIPE_SUFFIX = ".recipe.yaml"      # W2: the file kind of a session's flat copy of its template (`recipe_copy`, D-0975); the store knows it so that the deletion can name the two kinds apart

# PROVISIONAL wording (the owner reads it). Written by `app_root.build_app_root` at start when it is missing; never overwritten.
STORE_README_TEXT = (
    "SPARMVET-VIZ: the data files the app keeps\n"
    "==========================================\n\n"
    "When you upload a data file in the Data Import panel, the app keeps a COPY of it here, so that your session can be opened again on the data it was made on.\n"
    "The app also keeps here each session's own copy of its TEMPLATE, the recipe as one flat file (files ending in .recipe.yaml): the session works on that copy, so an edit of the template does not change it.\n"
    "Your own files are never replaced, moved or deleted by the app. Each copy is named by the hash of its content (the same file uploaded twice is kept once);\n"
    "INDEX.md says which original file each copy is and which sessions use it.\n\n"
    "Please do not edit, rename or delete these files by hand: a session whose copy is gone or changed cannot be restored, and the app says which file is missing.\n"
    "A copy is deleted by the app only when you delete the last session that uses it (the confirmation names the files).\n"
)

_CHUNK = 1 << 20


@dataclass(frozen=True)
class SessionFile:
    """One table of a session read from the store: where the copy is (`path`), its place in the store (`rel`, the register's `store_path`), the hash taken at
    upload and the name the user uploaded it under. The per-session mapping of the orchestrator holds one per table (`{table: SessionFile}`)."""
    path: Path
    rel: str
    sha256: str
    original_name: str


def stored_rel(sha256: str, suffix: str) -> str:
    """The place of a copy inside the store: `<first two characters of the hash>/<hash><suffix>` (a slash, whatever the system). PROVISIONAL layout."""
    return f"{sha256[:2]}/{sha256}{suffix}"


def path_of(store_root: Path, rel: str) -> Path:
    """The file of a copy. Refuses a place that would leave the store (a register edited by hand)."""
    if not isinstance(rel, str) or not rel or ".." in rel.split("/") or Path(rel).is_absolute():
        raise ValueError(f"'{rel}' is not a place inside the data store.")
    return Path(store_root).joinpath(*rel.split("/"))


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _place_once(target: Path, write) -> bool:
    """Put a file at `target` in one step: `write(temporary_path)` makes it, then it replaces `target`. False when `target` is already there (nothing is written). A write that fails
    leaves no partial file, and two tabs that keep the same bytes at the same moment both end with the one complete file."""
    if target.is_file():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    try:
        write(temporary)
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
    return True


def put(store_root: Path, source: Path, original_name: str, suffix: str) -> tuple[SessionFile, bool]:
    """Keep a copy of `source` in the store; returns `(the stored file, whether a new copy was made)`.

    The hash is taken ONCE, here (D-0744). A copy that is already there (the same bytes, uploaded earlier or by another tab) is not written again. A new copy is
    first written to a temporary file in its folder and then put in place in one step, so a copy that fails midway leaves no partial file and two tabs that keep
    the same bytes at the same moment both end with the one complete copy. `suffix` is the format of the file the table is read from (".tsv" or ".parquet")."""
    root = Path(store_root)
    sha = sha256_of(Path(source))
    rel = stored_rel(sha, suffix)
    target = path_of(root, rel)
    stored = SessionFile(path=target, rel=rel, sha256=sha, original_name=original_name)
    return stored, _place_once(target, lambda temporary: shutil.copyfile(source, temporary))


def put_bytes(store_root: Path, data: bytes, suffix: str, name: str) -> tuple[SessionFile, bool]:
    """Keep `data` (bytes made by the app, such as the flat copy of a template, W2) in the store under the hash of its content; same rules as `put`: one file whatever the number of sessions,
    written in one step. `suffix` names the kind of file (".recipe.yaml"), `name` is what the index and the deletion call it. Unlike `put` (a data file can be large) the
    file already in place is read, so a damaged file of the same name is put right again with the bytes in hand."""
    sha = hashlib.sha256(data).hexdigest()
    rel = stored_rel(sha, suffix)
    target = path_of(Path(store_root), rel)
    stored = SessionFile(path=target, rel=rel, sha256=sha, original_name=name)
    if target.is_file() and sha256_of(target) != sha:
        target.unlink()      # the name IS the hash of the content: a file here with other content was damaged outside the app, and the bytes in hand are the right ones
    return stored, _place_once(target, lambda temporary: temporary.write_bytes(data))


def _stored_records(register: Mapping) -> list[dict]:
    """Every record of a register that names a stored copy: the main data files, every metadata version (an earlier version stays referenced: the session
    recorded it, and the owner decides later what an update keeps, S7) and every the session's copy of its template (W2)."""
    out = []
    for rec in ((register.get("main_data") or {}).get("files") or {}).values():
        if isinstance(rec, Mapping) and rec.get("stored") and rec.get("store_path"):
            out.append(dict(rec))
    for rec in register.get("metadata_versions") or []:
        if isinstance(rec, Mapping) and rec.get("stored") and rec.get("store_path"):
            out.append(dict(rec))
    rec = register.get("recipe_copy")      # W2: the session's flat copy of its template (D-0975)
    if isinstance(rec, Mapping) and rec.get("stored") and rec.get("store_path"):
        out.append(dict(rec))
    return out


def references(sessions_root: Path) -> tuple[dict[str, set[str]], dict[str, str], list[str]]:
    """`(which sessions use each copy, the original name of each copy, the session folders that could not be read)`, from the registers (the truth; the index is
    not). A folder whose register cannot be read is listed: what it uses is not known."""
    from app.modules import session_register as sr
    used: dict[str, set[str]] = {}
    names: dict[str, str] = {}
    unreadable: list[str] = []
    root = Path(sessions_root)
    if not root.is_dir():
        return used, names, unreadable
    for path in sorted(root.glob(f"*/{sr.REGISTER_FILE}")):
        try:
            register = sr.read_register(path.parent)
        except Exception:      # noqa: BLE001 - an unreadable folder is reported to the caller, never used
            unreadable.append(path.parent.name)
            continue
        if register is None:
            continue
        for rec in _stored_records(register):
            used.setdefault(rec["store_path"], set()).add(register["session_id"])
            names.setdefault(rec["store_path"], rec.get("original_name") or "")
    return used, names, unreadable


@dataclass(frozen=True)
class StoredCopy:
    """A copy as the confirmation of a deletion names it: the original name, the date the copy was made, its size."""
    rel: str
    original_name: str
    size: int
    date: str

    @property
    def is_recipe(self) -> bool:
        """True for a the session's copy of its template (W2), False for an uploaded data file: the confirmation names the two kinds apart."""
        return self.rel.endswith(RECIPE_SUFFIX)


def _copy_of(store_root: Path, rel: str, name: str) -> StoredCopy:
    path = path_of(store_root, rel)
    try:
        stat = path.stat()
        size, date = stat.st_size, datetime.fromtimestamp(stat.st_mtime, timezone.utc).strftime("%Y-%m-%d")
    except OSError:
        size, date = 0, "no longer there"
    return StoredCopy(rel=rel, original_name=name or Path(rel).name, size=size, date=date)


def files_only_used_by(sessions_root: Path, store_root: Path, session_ids: Iterable[str]) -> list[StoredCopy]:
    """The copies that ONLY the sessions `session_ids` use (D-0722): what deleting them also deletes. A copy another session uses is not listed."""
    gone = set(session_ids)
    used, names, _ = references(sessions_root)
    return [_copy_of(store_root, rel, names.get(rel, "")) for rel in sorted(used) if used[rel] and used[rel] <= gone]


def remove_unreferenced(sessions_root: Path, store_root: Path, candidates: Iterable[str]) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """Delete the copies of `candidates` (store places) that no session refers to NOW; returns `(deleted, [(place, reason)] that could not be deleted, the session
    folders whose register could not be read)`.

    Called after the sessions were deleted, so the references are read again: a copy that another session started to use in between (another tab) stays.
    While any register cannot be read, NOTHING is deleted: what that session uses is not known, and an uploaded file must never be lost for it (the caller says
    so and names the folders)."""
    used, _, unreadable = references(sessions_root)
    if unreadable:
        return [], [], unreadable
    deleted, failed = [], []
    for rel in sorted(set(candidates)):
        if used.get(rel):
            continue
        try:
            path = path_of(store_root, rel)
            if path.exists():
                path.unlink()
            deleted.append(rel)
            try:
                path.parent.rmdir()      # the folder of the first two characters, when it is empty
            except OSError:
                pass
        except (OSError, ValueError) as exc:
            failed.append((rel, str(exc)))
    return deleted, failed, []


def session_files_of_register(register: Mapping, store_root: Path, metadata_version: str | None = None) -> dict[str, SessionFile]:
    """The per-session mapping of a register: `{table: SessionFile}` for every main table and the metadata version that the session read from the store.
    A table the session read from its usual place (the recipe's path, the pipeline's folder, a bundle) is not in it: it is read there again.

    `metadata_version` (S7): the version a Restore reads, the one its save was made on (`write_t3_ghost` records it); None, or a version the register does not have: the CURRENT
    version."""
    from app.modules import session_register as sr
    from utils.id_completion import METADATA_ID
    out: dict[str, SessionFile] = {}
    for table, rec in ((register.get("main_data") or {}).get("files") or {}).items():
        if isinstance(rec, Mapping) and rec.get("stored") and rec.get("store_path"):
            out[table] = SessionFile(path=path_of(store_root, rec["store_path"]), rel=rec["store_path"], sha256=str(rec.get("sha256") or ""),
                                     original_name=rec.get("original_name") or "")
    wanted = next((v for v in register.get("metadata_versions") or [] if metadata_version and v.get("id") == metadata_version), None)
    meta = wanted if wanted is not None else sr.current_metadata(dict(register))
    if meta and meta.get("stored") and meta.get("store_path"):
        copy = SessionFile(path=path_of(store_root, meta["store_path"]), rel=meta["store_path"], sha256=str(meta.get("sha256") or ""),
                           original_name=meta.get("original_name") or "")
        out[METADATA_ID] = copy
        for table in meta.get("tables") or []:      # D-1018: the tables that read the metadata file read the same copy (the demo's QA tables)
            out.setdefault(table, copy)
    return out


def stored_data_problem(register: Mapping, store_root: Path, metadata_version: str | None = None) -> str | None:
    """The plain refusal of a Restore whose kept copies are not usable, or None. The check is made here, at Restore (D-0744 allows a check at the choice of a
    session, at upload and at Restore; never at every read): a copy that is gone (deleted by hand) or whose content is no longer the hash recorded at upload.
    The file is named by its original name and date first, the short hash after (D-0724). PROVISIONAL wording. `metadata_version`: the metadata version the Restore reads
    (S7, `session_files_of_register`)."""
    from app.modules import session_register as sr
    from app.modules.error_notice import notice
    try:
        mapping = session_files_of_register(register, store_root, metadata_version)
    except ValueError as exc:
        return notice(f"Session {register.get('label') or register.get('session_id')} was not restored: its record names a place outside the app's data store ({exc})",
                      "delete the session and start a new one")
    gone, changed, not_carried = [], [], []
    imported = sr.imported_without(register)      # S10: copies the session zip did not carry
    for table, stored in sorted(mapping.items()):
        rec = _record_of(register, table, metadata_version)
        if not stored.path.is_file():
            (not_carried if stored.sha256 in imported else gone).append(f"{table} ({sr.file_words(rec)})")
        elif sha256_of(stored.path) != stored.sha256:
            changed.append(f"{table} ({sr.file_words(rec)})")
    if not gone and not changed and not not_carried:
        return None
    name = register.get("label") or register.get("session_id")
    parts = []
    if not_carried:
        parts.append("this session was imported from a session zip, and a session zip carries no data files: the app has no copy of " + "; ".join(not_carried))
    if gone:
        parts.append("the copy the app kept of " + "; ".join(gone) + " is no longer in the app's data folder (it was deleted outside the app)")
    if changed:
        parts.append("the copy the app kept of " + "; ".join(changed) + " was changed outside the app and is no longer the file that was uploaded")
    return notice(f"Session {name} was not restored: " + ", and ".join(parts) + ". No audit step and nothing else of it was put into this view",
                  ["upload the same file again in the Data Import panel: the app keeps it again and opens this session's data",
                   "or delete this session in the Session Management panel"])


def _record_of(register: Mapping, table: str, metadata_version: str | None = None) -> dict:
    from app.modules import session_register as sr
    from utils.id_completion import METADATA_ID
    wanted = next((v for v in register.get("metadata_versions") or [] if metadata_version and v.get("id") == metadata_version), None)
    meta = dict(wanted or sr.current_metadata(dict(register)) or {})
    if table == METADATA_ID or table in (meta.get("tables") or []):
        return meta
    return dict(((register.get("main_data") or {}).get("files") or {}).get(table) or {})


def write_index(store_root: Path, sessions_root: Path) -> None:
    """Write `INDEX.md` (a table: short hash, original name, date, size, the sessions that use each copy) from the registers and the files in the store.

    Never the truth (the registers are); written again after an upload, a new session and a deletion. A copy no session uses is listed with "no session".
    Raises OSError when it cannot be written: the caller says so in the log and goes on (the index is for a person who opens the folder)."""
    root = Path(store_root)
    if not root.is_dir():
        return
    used, names, unreadable = references(sessions_root)
    rows = []
    for path in sorted(p for p in root.glob("??/*") if p.is_file() and not p.name.startswith(".")):
        rel = f"{path.parent.name}/{path.name}"
        copy = _copy_of(root, rel, names.get(rel, ""))
        sessions = ", ".join(sorted(used.get(rel, ()))) or "no session"
        rows.append(f"| {path.stem[:12]} | {copy.original_name if names.get(rel) else '(name not recorded)'} | {copy.date} | {copy.size} | {sessions} |")
    text = ["# The data files the app keeps (index; the sessions are the truth)", "",
            f"Written {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC. See README.txt.", "",
            "| Hash (short) | Original file | Kept on | Size (bytes) | Sessions that use it |", "|---|---|---|---|---|", *rows]
    if unreadable:
        text += ["", f"Session folders that could not be read (what they use is not known): {', '.join(unreadable)}"]
    temporary = root / f".{INDEX_NAME}.{uuid.uuid4().hex}.tmp"
    try:
        temporary.write_text("\n".join(text) + "\n", encoding="utf-8")
        os.replace(temporary, root / INDEX_NAME)
    finally:
        temporary.unlink(missing_ok=True)


def session_intake(files: Mapping[str, SessionFile]) -> dict[str, dict]:
    """The per-session mapping in the form the register records it (`session_register.describe_files`, `intake`): `{table: {"sha256", "original_name", "source":
    "uploaded", "store_path"}}`. The register uses an entry only while the file read still has that hash."""
    from app.modules.session_register import SOURCE_UPLOADED
    return {table: {"sha256": f.sha256, "original_name": f.original_name, "source": SOURCE_UPLOADED, "store_path": f.rel} for table, f in files.items()}
