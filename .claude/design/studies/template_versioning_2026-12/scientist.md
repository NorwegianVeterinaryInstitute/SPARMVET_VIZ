# Q61 scientist and data scientist view

Recommendation: V3 (explicit info.version plus hash check), with the recipe hash also shown in every export. V2 alone is the weakest for a reader.

Verified today
- Export records recipe_id, the hash of the session's copy (first 12 chars in words, full in effective_run.yaml), the day the copy was taken, and the session id (recipe_copy.py:265-278; export_handlers.py:223). No version number; none exists.
- Lookup key is id plus data hash only (session_register.py:517-523); recipe hash is stored (session_manager.py:558) but not in the key.
- A template edited in place: the old session silently keeps its copy (recipe_copy.py:226-234). Nothing tells two analysts on the same data and same id that they hold different templates. The only distinguishing mark is the hash in the export.

Options
- V1 (name = version): pros: readable, fits ADR-092, key unchanged (V, ADR-092). Cons: relies on the author renaming; an in-place edit of st22_v2 changes nothing visible (R, run by reading code). Also id changes break comparisons across versions.
- V2 (hash in identity): pros: no human error; an edit always separates sessions (R). Cons: no readable label; a reviewer sees 12 hex chars; every whitespace/comment edit makes a new session (if the hash is of the flattened text; D-0979 allows a diff) (R).
- V3: pros: readable label plus enforcement; a changed template with the same version is refused, so no silent drift. Cons: more rules; the author may bump needlessly; the key must include the version (R).

Does versioning solve the collision? Only if the version (or hash) enters the identity key. Then "Start a new session on the new template" has a different key from the old session, so no DuplicateSessions. If the user restarts on the same version, the collision remains and must stay refused.

Silent risks (first): in-place edit with the same id and no refusal; the key ignores the stored hash.

The user must be told: which version each session runs, whether the template on disk differs from the session's copy, the data hash, and that a changed template is refused as same version.
