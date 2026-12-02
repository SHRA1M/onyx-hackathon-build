# Order 42d, interim: stop 1 at the source line (2026-12-02)

**Interim.** Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42d-judges-page-itu-run-2026-12-02.md`.
Branch `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`, head `551a0b3`. Built on Opus.

**What was run:** check 1 (fit check) only. **Nothing was edited**: no change to `scripts/build_judges_42.py`,
`docs/judges/`, or any test. Checks 2 to 5 not run.

**Why it stopped:** the order's stop line "The source line cannot name the record in a way the page already uses."

## Check 1: fit check

- Head `551a0b3` (order 42c), up to date with `origin/final-judges-page`; `git diff --stat HEAD` empty. 42c's commit
  and its report-back `docs/report-back/2026-12-02-final-order-42c-judges-page-iyas-look-2.md` are present.
- The table under "ITU's reference code" today (`docs/judges/data.js`, from `scripts/build_judges_42.py` lines 300 to
  301): one row, "a measured side-by-side with ITU's reference code" / "not run".
- Its source line today (script line 302, `src("docs/annex.md", "kb/export/InputDocs/Inputs.md", team=True)`) shows:
  "Source: `docs/annex.md`, `kb/export/InputDocs/Inputs.md`. The read is the team's own and its file is kept outside
  the repository."
- The two rows' words are clear and fit the table. No stop there.

## The question for hq

The page names a record kept outside the repository in only two fixed ways, both written by earlier rulings:

1. `team=True`: "The read is the team's own and its file is kept outside the repository." (a team's read of recorded
   answers). **This line is already on the ITU source line.**
2. `design=True`: "the team's design notes, kept outside the repository."

Neither names a run record. The order 45 report-back is neither a read of answers nor design notes. A source path
cannot be given: the page's check names only files in the repository, and the report-back is not in this worktree.

Recommended: (a) leave the source line as it is. Its team sentence already says a team file outside the repository
stands behind the part, and the order 45 report-back is read by a Fable ruling as that file. No new words. The cost:
the line does not say "run".

Other ways:

- (b) hq writes one new fixed sentence for a run record (for example, words like "The run's record is the team's own
  and is kept outside the repository."), added to the page's own words. New words: they need hq's text, not mine.
- (c) commit the order 45 report-back into this branch so the line names it as a path. This adds a file the order
  did not name and widens the scope.

The next session builds the two rows and whichever source line hq picks, then runs checks 2 to 5.
