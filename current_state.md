# Current State

Update this file after every significant interaction so the next session can
pick up context without re-deriving it. Read it first at the start of a
session.

## Last updated
2026-12-27

## Branch
`main`, tracking `origin/main` (github.com/wolfy-42/peakrdl-pdflight, public).

## Status
- Local history rewritten (2026-12-27): own commits and the tags `v0.1.0`/`v0.1.1`
  now use `wolfy-42`; Paul Roukema's and GitHub's commits keep their authors but have
  new hashes. Not pushed yet (force-push needs the user's OK).
- AI scaffold added: `CLAUDE.md`, `rules.md`, `issues.md`, this file.
- `docs/`: master copies of `peakrdl_register_properties.md` and
  `peakrdl_register_properties_to_doc.md` (moved from peakrdl_ai_installation_manager);
  their pdflight columns describe 0.2.0.
- Version 0.2.0 committed and tagged `v0.2.0` locally (2026-12-27): "SW access" column
  with the access keywords, access key row per field table (with warnings for
  `rw1`/`w1` or `singlepulse` + `onwrite`), access legend after the contents
  (`rules.md` rules 15-17); `tests/` (unittest, 5 tests, pass); author text
  `wolfy-42` in all headers. Extended descriptions reviewed by the user.
- `pikepdf` installed in `dev/tools/peakrdl/venv` (`make install_local`).

## In-progress work
(none)

## Done 2026-12-27
- Access legend got an Effect column ("<trigger> → <result>") and coloured RDL
  examples with one statement per line (commit `7a0d13f`, tag `v0.2.0` moved there).
- Pushed with the user's OK: rewritten `main` (force, with lease), tags
  `v0.1.0`/`v0.1.1` (force) and `v0.2.0`. Old hashes (incl. Paul Roukema's commits
  and PR #1) no longer match; other clones need a re-clone or reset.
- peakrdl_ai_installation_manager now pins `v0.2.0` and its `peakrdl_repos.zip`
  holds 0.2.0.

## Notes for next session
(none)
