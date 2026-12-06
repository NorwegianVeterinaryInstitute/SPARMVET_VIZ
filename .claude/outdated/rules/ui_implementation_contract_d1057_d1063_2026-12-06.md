Replaced on 2026-12-06 by D-1057 to D-1063 (the live file); live file: .claude/rules/ui_implementation_contract.md. Old wording, an archive, not a rule.

---
one session per recipe and main data, see §12d).

---
- Never restored by itself: the user clicks Restore (§12d); the app reopens the session of the recipe and its data and says so once.

---
The question is not asked when a session already exists on exactly these example files: the view reads that session's copies (PROVISIONAL reading of "the first run").

---
Choosing one opens the session of that template on the exact data files read (D-0999), and the view runs that session's OWN copy of the template:

---
HOME shows one amber notice above the theater (`#home_template_notice`, output `template_notice_ui`)

---
"Start a new session" asks first (D-1028): the question names the old session, its audit steps (how many and where they are written), the audit log and the copies that go with it, and says that the data stays the same; Cancel changes nothing; the yes deletes the old session and the view runs the template as it is now in a new session with no audit steps, on the same data: the uploaded main data and the current metadata the view reads are kept (PROVISIONAL, a coordinator reading of D-1028).

---
the app does not watch the file, so the notice appears when HOME is drawn again.

---
(a plain Delete, Delete All, or "Start a new session")

---
**Nothing is written into the templates folder** and no folder of imports is made.

---
- User `label` (editable inline; the default is built from the recipe's name and the main data file names and dates)

---
| `report.qmd` | Quarto source: front-matter, filter table, figure includes, data section, **Audit steps** section (one table: Step / Written at / Action / Details / Justification / Plots built from it) |

---
The same bundle imported twice, or into the app that exported it with no audit step, finds the session that holds that recipe copy and those files: none is made and the message says so.
