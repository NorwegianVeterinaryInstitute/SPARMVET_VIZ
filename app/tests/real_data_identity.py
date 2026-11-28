"""The identity of the data the browser test app really opens, computed the way the app computes it (one helper for the browser tests that seed sessions).

G1 guard (Eve 2026-11-28): a Restore is refused unless the session was made on the data now on disk, so a seeded session must carry the REAL per-file
hashes. `data_identity(recipe_id)` returns `(data_batch_hash, source_files)` where `source_files` is `{table: path}`: the files `DataOrchestrator.get_source_files`
finds for the recipe (the call `_sync_session_provenance` makes) and the hash `batch_hash_of(dataset_file_hashes(...))` (the same call). Used only in the test process:
the bootloader and the deployment are the ones of the test app.

S1: a session is a register (`app/modules/session_register.py`), one per recipe and main data. `real_files(recipe_id)` gives the `{table: {"path", "sha256"}}` record HOME keeps (`data_files`),
and `seed_register` writes a register of a chosen recipe on chosen files into the sessions folder, like the app would.
"""
from pathlib import Path


def data_identity(recipe_id: str) -> tuple[str, dict[str, str]]:
    from app.modules.cache_keys import batch_hash_of, dataset_file_hashes
    from app.modules.orchestrator import DataOrchestrator
    from app.src.bootloader import bootloader
    orchestrator = DataOrchestrator(
        data_analysis_recipes_dir=bootloader.get_location("data_analysis_recipes"),
        raw_data_dir=bootloader.get_location("raw_data"),
        data_lookup=bootloader.data_lookup,
        imports_dir=bootloader.get_imports_dir(),
    )
    files = orchestrator.get_source_files(recipe_id)
    return batch_hash_of(dataset_file_hashes(files)), {k: str(Path(v)) for k, v in files.items()}


def real_files(recipe_id: str) -> dict:
    """`{table: {"path", "sha256"}}` of the data files the app really opens for the recipe (what HOME keeps as `data_files`)."""
    from app.modules.cache_keys import dataset_file_hashes
    _hash, files = data_identity(recipe_id)
    hashes = dataset_file_hashes(files)
    return {t: {"path": str(p), "sha256": hashes[t]} for t, p in files.items()}


def seed_register(sm, recipe_id: str, recipe_sha: str, files: dict, label: str = "", steps: list | None = None) -> str:
    """Write a register (and, with `steps`, one save) into the sessions folder of `sm`; returns its id. Two registers of one recipe on one main data are an error state of the app:
    a test seeds at most one on the real data of the open recipe."""
    from app.modules import session_register as sr
    register = sr.new_register(recipe_id, recipe_sha, files, label=label)
    sr.write_register(sm.root / register["session_id"], register)
    if steps:
        sm.write_t3_ghost(register["session_id"], steps, {})
    return register["session_id"]
