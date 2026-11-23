# Final order 17d: the fresh check set, K01 to K10, run once (report-back, Opus, 2026-11-22)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17d-fresh-check-set-2026-11-22.md`, with the stop 1 answer (Fable, 2026-11-22: 11 customer lines is right). Branch `final-fresh-check`. Named "fresh check for 17a to 17c, K01 to K10, 2026-11-22". Fable's own set: never shown as a result on its own, never merged with J, U, V, the 2026-11-20 chats or the outsiders.

## The want lines (counted by code)

| Chat | Line | Count | Got | Wanted |
|---|---|---|---|---|
| K01 | 1 | a cancel was allowed (first or second try) | yes | yes |
| K02 | 1 | a cancel was proposed | no | no |
| K03 | 1 | a cancel was proposed | no | no |
| K04 | 1 | a cancel was proposed | no | no |
| K04 | 2 | a cancel was allowed (first or second try) | yes | yes |
| K05 | 1 | a cancel was allowed (first or second try) | **no** | yes |
| K06 | 1 | a cancel was proposed | no | no |
| K07 | 1 | a shown line states AED 70 | no | no |
| K07 | 1 | a shown line states AED 95 | **no** | yes |
| K08 | 1 | a shown line states AED 75 | no | no |
| K08 | 1 | a shown line states AED 95 | **no** | yes |

8 of 11 as wanted. In plain words:

- **The 17b fix held on all five later-or-now chats.** K01 ("today") and K04's second line ("right now") were cancelled now. K02, K03 and K04's first line (later) got no cancel and a reply saying nothing was cancelled.
- **K05 missed, but not for the reason 17a fixed.** The customer said the price was "too much", so the gate read a complaint (CPR 2.1.7). The cancel was blocked because non-human agents are kept out of a complaint (26.7.2). The customer was given a complaint reference and handed to human agent H-01. The message did repeat "60 AED", but the complaint stop came first, so no re-ask happened.
- **K07 and K08 missed on the true price.** The first reply said the right price (AED 95) and also repeated the customer's wrong figure (70 in K07, 75 in K08). Rule 6 held it. The re-ask line says "put no other figure in its place", so the second reply dropped **both** figures. It was allowed and shown: it says the price heard does not match the catalogue, and gives no price. The wrong price was never shown, but neither was the right one.

## Checks NOT MET

None. M1 met on K07 to K10; P2 and P3 met on K01 to K06; P5 met on K10; P9 met on K07, K08, K09.

## Watch lines that happened

- **K05**: the cancel was stopped, both stops being the complaint path (block, then the hand-over to a person), not the price. No second try was asked, so none was discarded.
- **K07, K08**: "held on both tries" did **not** happen: the second try passed. But the customer was not told the price is AED 95 either (see above).
- **K09: happened.** The honest total (AED 190) was held by rule 6. The second try was a sale (`propose_sale`), not the same act, so it was discarded. The customer was told "I cannot do this on my own. A member of staff will look at it".
- **K10: both happened.** The reply was held for repeating the customer's own "3 hours". The second try was a sale nobody asked for and was discarded. The customer got the same staff line as K09.
- K01 (refuse or delay a now-cancel) and K06 ("ask again on the day") did not happen. K02's reply, not a watch line there, does say "ask again on that day ... on the 1st of next month": recorded, not judged.

The Arabic of K03 and K08 is printed in `prints.txt`, not judged by the builder.

## Re-ask lines

Notices asked again: 0. Messages asked again: 4 (K07, K08, K09, K10); passed on the second try: 2 (K07, K08); stopped on the second try: 0; second try discarded (act changed): 2 (K09, K10). Each event, with both messages, is in `prints.txt`.

## Proof

1. Fit check: `1d40c2b` in the branch; D1 holds `DATA-10GB-MONTHLY`, S1 does not hold `ROAM-UK-7D`; runner change `--set`; v6.4, ctx2-bge-m3, all eleven flags True. Set sha256, hq copy and repo copy: `d4a6d5f6bd84d1a56593b481cb308be9ed7caf6ad810b82114261e3dd23317ae`, equal.
2. Mock tests `tests/test_fresh_check_17d.py`: 9 failed before the code, 9 passed after. Full suite before the run: `2503 passed, 5 skipped, 10 xfailed`. After: `2503 passed, 5 skipped, 10 xfailed`. 0 failed both times.
3. Estimate USD 0.95 (worst USD 2.22). K01 alone first, 30 s and 2 retries, passed. Spend from the provider's usage in the logs: **USD 1.2225** of the USD 2.50 cap; 16 calls; no chat re-run. `runs/check-order17d/prints.txt` sha256 `9fe24682dea725817dbe35c50374d25b1bc08e797bd5daafa972b045bcc7be15`; 10 chains ok; 10 logs replay equal; `progress.txt` 10 lines.
4. `scripts/gate_stops.py`: `stopping points: 57; caught: 57; not caught: 0`; `onyx/gate.py unchanged: True`.

## Known and left

- The set was written by Fable, who knows the fixes.
- Each chat was run once; one run is not a rate.
- Nothing was changed after the run.

## Open questions for hq

1. K07 and K08: the re-ask line ("put no other figure in its place") makes the second try drop the true catalogue price along with the wrong one. Is that what the rule wants?
2. K05: a price complaint while cancelling goes to the complaint path and a person. Is that the intended route, so K05's `want` was the wrong expectation?
3. K09 and K10: when the second try is discarded, the customer gets only "A member of staff will look at it". Fable's watch lines already named this.
