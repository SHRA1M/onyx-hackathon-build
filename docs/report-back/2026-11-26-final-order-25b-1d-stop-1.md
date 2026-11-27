# Final order 25b-1d, stop 1: "rules that bind us" is also in a second customer sentence (2026-11-26, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1d-general-reason-2026-11-26.md`. Branch `final-words-buttons`, head `88e55ea`. **Interim. Nothing changed.** No file was edited; no check after the fit check was run.

## The stop, in one line

The fit check found "rules that bind us" in a second customer sentence, `sentences.blocked` (the pre-25b-1 sentence), not only in the reason 'general'. The order says: a hit that is not the customer reason or its pin, stop; list it and change nothing there.

## What the fit check found

1. Head `88e55ea`; no tracked change; untracked files only those already there. Met.
2. `grep -rn "rules that bind us"` over `onyx/`, `tests/`, `scripts/`:
   - `onyx/data/live_text.json` line 286: `block_reasons.general.en`, "the rules that bind us do not allow it". The customer reason this order changes.
   - `onyx/data/live_text.json` line 15: **`sentences.blocked.en`**, "This cannot be done under the rules that bind us. A member of staff can explain: {why}". Its Arabic (line 16) says "الأنظمة الملزمة لنا", the same wording. Source "new". **Not the customer reason, not a pin: the stop.**
   - No test pins either string by those words.

## Where `sentences.blocked` is shown

- `onyx/live.py` line 695: shown to the customer when the flag `agreed_sentences` is off. Line 692 (flag on, the live settings) uses `sentences_v2.blocked` with the reason. So the live server does not show it today. A session with the flag off, and every replay of a log recorded before 25b-1, does.
- Committed recorded logs and prints that a judge can open carry the line as it was shown at the time:
  - `runs/check-order10/typed-2026-11-20/T05-S1-en.jsonl`, `T06-S1-en.jsonl`, `runs/check-order10/typed.log`
  - `runs/check-order17/J03-S1-en.jsonl`, `J06-D1-en.jsonl`, `J13-S3-en.jsonl`, `J14-S2-en.jsonl`, and the four `J03/J06/J13/J14-transcript.json`; `runs/check-order17/prints.txt`
  - `runs/check-order24/typed/T06-S1-en.jsonl`, `runs/check-order24/typed.log`, `runs/check-order24/prints-2026-11-25.txt`
  - `runs/check-words-buttons/sentences-filled.html` (today's page, the reason 'general' block: this order rebuilds it)
  - `docs/report-back/2026-11-21-final-order-14f-fit-check-stop.md` (a quote in an old report)
- The committed logs in `runs/` are in "Do not touch" (their chains prove they were not edited).

## Questions for Fable

1. Should `sentences.blocked` (en and ar) also change? If yes, the new text has to come in a strings file, since the builder writes no Arabic. If no, the order goes on as written and this sentence is left, with a line in "Known and left".
2. The recorded logs, transcripts and prints in `runs/` keep the old line as the record of what was shown. Confirm they stay as they are.

## Not done

Done-means 2 to 7: not run. Nothing copied, no test, page or CHANGELOG changed.

Limits kept: no model call, no Sandbox, USD 0. Owner of any failure: Iyas.
