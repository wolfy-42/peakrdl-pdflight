# Project Rules

All rules for peakrdl-pdflight, as one numbered list.

## General

1. **Before changing any file, read its current contents first, and keep a copy of the old revision before applying changes.** Never edit blind or overwrite without a backup of what was there. For a git-tracked file, a committed state already serves as that backup; for anything else (uncommitted work, generated/scratch files), save a copy of the old version before modifying it.

2. **All rules for this project are stored in `rules.md` as a numbered list.** Do not put rules elsewhere (README.md, CLAUDE.md, comments, etc.) — add new ones here, keep the numbering sequential.

3. **Every conflict, open question, pending decision, or missing piece of information is tracked in `issues.md`**, numbered `ISU.<task>.<group>.<item>` as defined at the top of that file. When an issue is resolved, delete its entry entirely — do not just mark it done.

4. **Before executing a build or a release (tag, push of a new version), ask the user to confirm `issues.md` has no remaining open issues.** Do not go ahead while issues are outstanding without explicit user confirmation to proceed anyway.

5. **Always re-read a file right before changing it, never rely on an earlier in-conversation read.** The user may edit files directly outside the AI interface (IDE, other tools) between turns; a stale in-context copy can silently overwrite those edits. This is in addition to rule 1 — re-read for freshness even if the file was already read earlier in the session.

6. **Save the current state to `current_state.md` whenever the interface has been idle for 15 minutes.** Do not wait for the next significant action: record the status, in-progress work, and notes for the next session so nothing is lost if the session ends or the context resets. Following rule 5, re-read `current_state.md` before updating it.

7. **Use as few Bash commands as possible.** Prefer the dedicated Read, Edit, Write and search tools for reading, changing and finding files. Use Bash only when no dedicated tool can do the job, and combine related steps into one command instead of running many small ones.

8. **Never assume — always ask.** When anything is unclear, ambiguous or not specified (intent, scope, names, paths, values, versions, behaviour, which option to pick), ask the user before acting instead of choosing a default. This includes details that go beyond what was literally asked. If the question cannot be answered right away, record it in `issues.md` (rule 3) and do not act on a guess.

9. **Git identity: use the project identity only for the commit, restore the original before the push.** Before every `git commit` (also `--amend`, rebase, tag and history rewrites), set the repo-local identity: `git config --local user.name "wolfy-42"` and `git config --local user.email "wolfy-42"`. Right after the commit, and in any case before every `git push`, restore the original by removing the local override (`git config --local --unset user.name` and `git config --local --unset user.email`), so the global git identity applies again; the push is done with the original identity. Only the repo-local config is changed, never the global one. Never write the original name or email into a project file.

## Output conventions

10. **Hex numbers use capital digits and a `0x` prefix; addresses are zero-padded to the widest absolute address in the map.**

11. **Layout:** title page (title, top RDL file name, top name and desc, generation time), table of contents, access legend, then one numbered section per block, memory and register (`1`, `1.x`, `1.x.y`, ...). Every block (addrmap/regfile) below the top starts on a new page.

12. **Numbered headings, table of contents entries and the title page title/name/desc are dark blue.** Every section links up to its parent and back to the table of contents; every heading is a PDF bookmark.

13. **Header: the title. Footer: the PeakRDL modules used with their versions (left) and "Page N of M" (right).**

14. **The PDF is written with object streams (pikepdf) to keep it small.**

15. **Software access text:** the "SW access" column shows RDL keywords joined by `, `, in this order: `sw` value, `onread`, `onwrite`, `singlepulse`, `swwe`/`swwel`, `swmod`, `swacc`, `rd_swacc`, `wr_swacc`. A property given by a reference shows `<keyword> = <path>`. The text wraps only between keywords; if the widest keyword does not fit, the column is widened for that table.

16. **Access key row:** every field table that uses a side-effect keyword ends with one row spanning all columns, 7 pt: `Access key: <keyword> = <short description>; ...`, keywords in legend order. Plain `r`, `w`, `rw` are not explained. A field with `rw1`/`w1` plus an `onwrite`, or `singlepulse` plus an `onwrite`, gets a warning in that row.

17. **Access legend:** an unnumbered "Access legend" section on its own page after the table of contents, in the table of contents and bookmarks, lists all side-effect keywords in a table Keyword | Effect | Description | RDL example. Effect is written `<trigger> → <result>` (e.g. `SW write → bits written 1 are cleared`). Description holds the short description in bold and an extended description. RDL examples have one statement per line, 4-space indent, coloured: `field {`/`}` dark blue bold, property names dark magenta, values dark green, instance name and bit range black bold. It is always generated (no switch).

## Repository

18. **`issues.md` uses the `ISU.<task>.<group>.<item>` numbering defined at its top.**

19. **`docs/peakrdl_register_properties.md` and `docs/peakrdl_register_properties_to_doc.md` are the master copies.** Edit them here; their paths are relative to the `dev/tools/peakrdl` folder where all PeakRDL repos are checked out.

20. **Author text in file headers is `wolfy-42`** (`Author : wolfy-42`, `Updated : yyyy-mm-dd / wolfy-42 - ...`). Other contributors' existing initials stay as they are.

21. **Tests use the standard library `unittest`** (`python -m unittest discover -s tests`), run with the Python of the peakrdl venv.

22. **Use a sub-agent for any task expected to take longer than about 10 seconds.** Hand it the goal, the files to look at and the constraints (these rules apply to its work too); the main session keeps the conversation with the user, makes no decision on the user's behalf and reports the sub-agent's result. Only actions that take less than about 10 seconds are done directly in the main session.
