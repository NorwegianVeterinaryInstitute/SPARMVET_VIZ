Replaced on 2026-12-06 by D-1061 and D-1062 (the live file); live file: .claude/design/session_workspace.md. Old wording, an archive, not a rule.

---
question 1 is answered by D-0999 (one session per template and the exact same set of main data files; "Start a new session on the new template" is W7, not W2)

---
Rests on D-0954, D-0958, D-0979, D-0999, D-1028 (question 1 is answered: "Start a new session" first asks to delete the old session, so the identity rule is not changed before the demo).

---
1. **Two sessions on one recipe and one main data (D-0723).** "Start a new session on the new template" makes a second session on the same data. Options: a. the identity of a session becomes the template VERSION (its content hash) plus the main data; the old session stays and can be restored; b. keep D-0723 strictly: the user deletes the old session first. **Recommendation a**: nothing is lost; the label (template date) tells them apart.

---
W7's "Start a new session on the new template" hands the old data to the intake before the old folder is deleted.
