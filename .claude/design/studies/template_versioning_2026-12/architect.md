# Item 61, architect + developer (checked 2026-12-03)

**Does versioning solve the collision?** Yes, only if the version is part of the lookup key (session_manager.py:547, session_register.py:517-523) AND something forces a changed template to carry a new version. The copy (W2) already gives reproducibility (DECIDED D-0954, D-0975); versioning only gives the second session a different key. Not a new decision: it adds to D-0999 and ADR-092. Recipe-version study asked 2026-11-20 (ledger 704), nothing built. Release versioning deferred until after the demo (D-0824).

**Fact she may have missed:** `info.version` already exists, free text ('1.8', '0.1'; spec: "the author's own version", recipe_format_spec.md:266), and nothing checks it.

- **V1 (version in file name):** pro: no identity code, all id-keyed places separate (ADR-092, decided). Con: an in-place edit under the same name still collides (nothing forces a rename); "v2 follows v1" not recorded; two list entries. Effort: close to none, plus a rename path in BLUEPRINT. Risk: low, but it does not stop the collision by itself.
- **V2 (hash in the key):** pro: automatic, no discipline. Con: no readable number; hash and id enter the stored tables (`<id>@<table>`, orchestrator.py:42-54), imports folder, audit log and export, which key by id only, so two sessions of one id could share names (check). Effort: key plus about 8 of the 10 A5 places. Risk: high.
- **V3 (info.version + hash check):** pro: readable, enforced, matches how authors already work. Con: makes a free key an identity key (a spec change); same id-keyed places as V2. Effort: V2 plus the checker and the spec. Risk: medium-high.

**Recommendation:** none before the demo. W7 needs "refuse, tell the user" at most. After the demo, V1 plus an enforced rename (compare by D-0979), or V3 if a version is wanted.

**Opening:** the newest session opens by default; older ones are listed, never hidden or deleted without asking (D-0958, D-1024).

**Tell Eve:** versioning is for production only, development deletes old sessions (D-0962), and the cost differs by option.
