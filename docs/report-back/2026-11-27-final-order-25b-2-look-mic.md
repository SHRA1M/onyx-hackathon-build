# Final order 25b-2, the look and the mic: report-back (2026-11-27)

Opus, branch `final-look-mic`, worktree `D:\Projects\engineering\onyx-look-mic`. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-2-look-and-mic-2026-11-27.md`. Interim before this: `docs/report-back/2026-11-27-final-order-25b-2-look-mic-interim.md` (fit check, what was built, the browser walk in detail).

## In plain words

Part A (the look) is whole. Part B (the mic) is whole, except that B.8 stopped after three of the four sentences: Iyas ended the test himself ("it worked, no need"). The full suite before and after: 0 failed each. `gate_stops.py`: 59 of 59. No model call, no money, the Sandbox not used, the main folder not touched. PR against `final`, not merged.

## Done means

1. **Fit check:** the seven answers are in the interim report-back, section "Fit check". Item 5 is now finished (below).
2. **Part A:** A.7 a, b, c in `tests/test_look_mic_25b2.py` (font routes 200 `font/woff2`, an unmapped path as before; security headers equal whole; every `id` and `data-text` key kept, by code against `origin/final`). A.7 d in `scripts/walk_look_mic.py`: visible words equal before and after at 11 steps. A.9: `document.fonts.check` true for "IBM Plex Sans" and "IBM Plex Sans Arabic"; scrollWidth 390 = clientWidth 390 on both pages; no policy error in the console. All passed (walk 26 of 26).
   Screenshots, `D:\Projects\engineering\onyx-look-mic\docs\report-back\order25b2-shots\`, 19 files. Each is named by page, width, language and moment: customer at 1280 and 390, English and Arabic, at `1-start` (before the start), `2-answer-offer` (a chat with an answer and the offer box), `3-code` (a sale waiting, code box open), `4-with-staff` (after a hand-over); staff at 1280: `1-sign-in`, `2-case-hold` (a case open with a hold), `3-adviser-answer`. The one-line look of each was checked in the 2026-11-27 build session; they were not reopened in this session.
3. **Part B:** B.7.1 to B.7.7 passed in the walk (detail in the interim). B.8, `runs/check-look-mic/mic-spoken.txt`, as they came:

```
1 | en-US | said: "Add the UK bundle." | written: "at the UK bundle "
2 | en-US | said: "What plan am I on?" | written: "what plan am I on"
3 | ar-AE | said: "بدي أضيف باقة بريطانيا" | written: "بدي اضيف باقه بريطانيه "
4 | ar-AE | said: "بدي أقدّم شكوى على آخر فاتورة" | not run: Iyas stopped the test after sentence 3 ("it worked, no need")
```

   Before the four, Iyas tried the button once on his own words in English; the whole sentence landed in the box and was cleared without sending. Not saved as a result.
4. **Suites:** before (`dcbbf1e`, in `D:\Projects\engineering\onyx-before-25b2`) `3044 passed, 5 skipped, 10 xfailed in 946.88s`; after (`215e3f8`) `3049 passed, 5 skipped, 10 xfailed in 994.85s`. 0 failed each; the 5 more are this order's tests. Run one at a time; neither stopped for memory. `gate_stops.py`: `stopping points: 59; caught: 59; not caught: 0`, `onyx/gate.py unchanged: True`. Logs in `runs/check-look-mic/` (gitignored).
   `git diff --stat origin/final`: `onyx/pages/page.css`, `customer.html`, `staff.html`, `chat.js`, `staff.js`, `onyx/server.py`, `onyx/data/page_text.json`, `tests/test_look_mic_25b2.py`, `CHANGELOG.md`, the report-backs and screenshots, the wrap files (background, brief, archive), and two scripts (below).
5. **CHANGELOG:** one line, 2026-11-27, order 25b-2.

## What differs from the order, and why

- Two scripts outside the allowed list: `scripts/mic_strings_25b2.py` (copies the six strings by code from the strings file, as the order asks) and `scripts/walk_look_mic.py` (the browser tests of A.7 d, A.9 and B.7). Both are test tooling; neither runs in the app.
- B.8 sentence 4 was not said: Iyas stopped the test after sentence 3.
- The server for B.8 needed `uv run --with sentence-transformers==6.2.0` to start (the search's hybrid encoder); on the mock.

## Known and left

- "No Arabic string of this order has been read by anyone but its writer. The Arabic check (a second AI read, then Iyas on all six, because all are new) is run by hq before the merge."
- "The mic uses the browser's speech service. By the browser maker's documents the audio may be sent to that service. The page says so. It works only where the browser has speech recognition; elsewhere the button is not shown."
- "How well the browser writes spoken Arabic was seen on four sentences from one speaker. It is not measured."
- "The live pages have no dark look."
- "The staff page has no mic."
- Here, three sentences, not four: sentence 4 (Arabic, the complaint) was not said.

## Open questions for hq

1. Iyas asked, during B.8, for speech to go into the chat directly (sent without pressing Send). The order rules against it (ruling 8; "what the best builder would refuse"). Not built. His ask, for hq to rule on.
2. Iyas asked whether the assistant could speak its answers back (for example with ElevenLabs). Left out by name in this order ("speech read back to the customer"); a new paid service. Not built. His ask, for hq to rule on.
3. Fable to rule from the three lines above whether the mic is used in Arabic on the day.
