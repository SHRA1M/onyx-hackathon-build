# Order 66, the return arrow on /mizan: report-back (done)

1. Both `/mizan` drawings now show a loop: "held" goes down to "Staff on shift", and a new arrow of the same colour
   goes back up to the gate, labelled "released or answered".
2. On the PC drawing only "held" and its arrow moved (to the person's left). On the phone drawing the lower rows moved
   20 units down, the person 10 units left and arrow 5 12 units right, as the stop-1 ruling allows.
3. Nothing touches: 24 labels on each drawing, no new touch on the PC, none at all on the phone. Not merged: PR waits for Iyas.

Built on Opus 5.5, 2026-12-04, worktree `D:\Projects\engineering\onyx-pages`, branch `final-return-arrow` from
`origin/final` `6091fd1`. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-66-return-arrow-on-mizan-2026-12-04.md`.

## Stops, and who answered them

- Stop 1 (the label did not fit the phone drawing): written in
  `docs/report-back/2026-12-04-final-order-66-return-arrow-stop.md` (commit `65749a3`). Answered by Fable in
  `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-66-stop-1-ruling-2026-12-04-fable.md`: words kept, three
  bounded moves on the phone drawing. No other stop.

## How much of each ruled move was used (phone drawing)

| Move | Allowed | Used |
|---|---|---|
| Rows from "Staff on shift" down, lower; `viewBox` taller | up to 70 | 20 (914 to 934) |
| Person and "Staff on shift" sideways | up to 15 | 10 left |
| Arrow 5 and its number sideways | up to 12 | 12 right |

Moved down by 20 together: the person, "Staff on shift", the Care AI box and its words, the log box and its words, the
foot of the Sahab box (height 520 to 540), the three customers, their phones and three labels, numbers 3, 5 and the
lower 4. Arrows kept on the same ends: arrow 3 moved down whole; arrow 4's short leg (Care AI to band) now starts at 542;
arrow 4's long leg ends at 810; arrow 5 ends at 656 (log top 664). The upper number 4 stays on its leg at y 504. The
Care AI box did not move sideways; the Sahab box keeps its width.

Layout: "held" arrow straight down at x 80 to just above the head, "held" left of it; new arrow straight up at x 100
from the head to the band, `released` / `or answered` right of it, above the head's height. PC drawing: "held" arrow
down at x 314 to the left shoulder, "held" left of it; new arrow up at x 366 from the right shoulder to the band,
`released` / `or answered` right of it. Both labels are one `<text>` with two `tspan`, class `mz-hold-text`, start
anchor: step 4's CSS rule was not needed, `page.css` unchanged.

## Done means

**1. Fit check prints** (before any edit; full text in the stop file):
- `origin/final` `6091fd1`; branch start `6091fd1`.
- `onyx/server.py:88` `STAFF_CALLS = ("release", "refuse", "reply", "ask_adviser", "close")`;
  `onyx/server.py:89` `GATE_REFUSALS = ("override_refused", "staff_reply_refused", "case_close_refused")`;
  `onyx/live.py:940` `verdict = gate.override(case.verdict, approver, reason, self.log, case.request_id, self.on_shift())`.
- Tests reading `/mizan`: `test_mizan_page_62.py` (`LABELS` :46-49, comment :105, :115, `mz-num` :116),
  `test_fit_screens_65.py` (`== 23` :167, arrows :129), `test_four_tabs_44.py` (bar link only, :150).
- Overlap before:
```
1920x1080 wide: shown True, 23 labels, smallest 23.9 px, least gap -0.2 px, touches ["the telecom / regulator -0.2", "regulations, / letters, disputes -0.2", "the app chat, / Arabic or English -0.2"]
1366x768 wide: shown True, 23 labels, smallest 15.7 px, least gap -0.5 px, touches ["the telecom / regulator -0.5", "regulations, / letters, disputes -0.5", "the app chat, / Arabic or English -0.5"]
390x844 upright: shown True, 23 labels, smallest 14.2 px, least gap 3.1 px, touches []
360x740 upright: shown True, 23 labels, smallest 13.1 px, least gap 3.1 px, touches []
```

**2. Files and hashes.** `git diff 6091fd1 --stat` is printed at the end of this file. `page.css` unchanged.
sha256 before and after, equal (`diff` printed `SHA-EQUAL`):
```
3dfb1443faa37ee303d20e89ebae61bff1d04a23bba81c8e4f4bb6e88e98aa6f *onyx/server.py
c66a94b307908b578c94b33acd2180ae5b56ad399d0cf2ab54be3bdc01bf51d0 *onyx/live.py
46eb0da7a08d695ab0af882fda5f3858fad258287f5b92c7cb9a6b9bc3d5a808 *onyx/gate.py
```

**3. The diff of `mizan.html`**, printed whole at the end. Its hunks are at lines 78-81 (first `<svg>`, lines 16-90)
and 92-164 (second `<svg>`, lines 92-166). No changed line outside the two drawings.

**4. `tests/test_mizan_page_62.py`:** 7 passed in 0.45 s. Prints include "two drawings, each 24 labels as the order
names them; figures on the page: 3, 50,000, 57/2024" and "two drawings, each: 2 hold arrows with the hold arrowhead,
1 label 'released or answered' (mz-hold-text)". `mz-num` stays 6. The new test 7 would fail on `6091fd1`: that page
has one `mz-hold` arrow per drawing.

**5. `tests/test_fit_screens_65.py`, Playwright (chromium-1243):** `9 passed, 1 warning in 109.24s`, none skipped.
```
/mizan 390x844: wide drawing shown False; upright shown True, 365 px wide, 24 labels, smallest 14.2 px, least gap 3.1 px, touches []
/mizan 360x740: wide drawing shown False; upright shown True, 335 px wide, 24 labels, smallest 13.1 px, least gap 3.1 px, touches []
```
The warning is the old `\s` escape in the `TALL` string (Python SyntaxWarning), not new.

**6. Overlap after:**
```
1920x1080 wide: shown True, 24 labels, smallest 23.9 px, least gap -0.2 px, touches ["the telecom / regulator -0.2", "regulations, / letters, disputes -0.2", "the app chat, / Arabic or English -0.2"]
1366x768 wide: shown True, 24 labels, smallest 15.7 px, least gap -0.5 px, touches ["the telecom / regulator -0.5", "regulations, / letters, disputes -0.5", "the app chat, / Arabic or English -0.5"]
390x844 upright: shown True, 24 labels, smallest 14.2 px, least gap 3.1 px, touches []
360x740 upright: shown True, 24 labels, smallest 13.1 px, least gap 3.1 px, touches []
```
Wide: the same three old touches, none naming the new label, the new arrow, "held" or its arrow; smallest and least gap
equal to before. Upright: no touches.

**7. Shots** (`docs/report-back/order66-shots/`):
- `mizan-1920x1080.png`, `mizan-1366x768.png`, `mizan-390x844.png`, `mizan-360x740.png`: `/mizan` top.
- `mizan-390x844-upright-drawing-whole.png`: the upright drawing whole at 390 x 844, staff row included.

**8. Key scan:** `tests/test_pipeline_security.py`, `5 passed in 215.90s`, after the report-back commit and before
the PR; run once more after this last edit (see the PR's last commit).

**9. Merge and PR:** `git fetch` before the push: `origin/final` still `6091fd1`, so no merge was needed. Branch pushed
by explicit refspec. PR #81 into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/81. **Not merged.**
One CHANGELOG entry (2026-12-04).

## Edits to existing tests, old and new

`tests/test_mizan_page_62.py` `LABELS`, old:
```
          "Customers", "the app chat,", "Arabic or English", "held", "1", "2", "3", "4", "4", "5"]
```
new:
```
          "Customers", "the app chat,", "Arabic or English", "held", "released or answered", "1", "2", "3", "4", "4",
          "5"]  # final order 66: "released or answered", the return arrow
```
Test 4's comment, old: `# final order 65: two drawings, the wide one and the phone's upright one, each with the same 23 labels`;
new: `... each with the same 24 labels (66)`. Test 4's print reads `len(texts)`, so it now prints 24 with no edit.
New: `test_7_the_return_arrow_from_staff_back_to_the_gate`.

`tests/test_fit_screens_65.py` test 2, old: `assert len(tall["words"]) == 23 and ...`; new: `assert len(tall["words"]) == 24 and ...`.

## Not run

- The full suite and the freeze-log replay (Iyas, 2026-12-03: they run once on `final`).
- Iyas's live look on PC and iPhone.
- No model call, USD 0. No server, gate, rule, prompt or data file touched; `docs/judges/` not rebuilt.

## For hq

- Iyas's check: the four shots plus the whole-drawing shot.
- The phone drawing is now 20 units taller (934): on a 390 x 844 phone the page scrolls a little further to the text
  under the drawing.

## git diff 6091fd1 --stat (at the code commit 8761096)

```
 CHANGELOG.md                                       |   1 +
 .../2026-12-04-final-order-66-return-arrow-stop.md |  79 +++++++++++++++++++++
 docs/report-back/order66-shots/mizan-1366x768.png  | Bin 0 -> 85682 bytes
 docs/report-back/order66-shots/mizan-1920x1080.png | Bin 0 -> 129413 bytes
 docs/report-back/order66-shots/mizan-360x740.png   | Bin 0 -> 39319 bytes
 .../mizan-390x844-upright-drawing-whole.png        | Bin 0 -> 43027 bytes
 docs/report-back/order66-shots/mizan-390x844.png   | Bin 0 -> 52199 bytes
 onyx/pages/mizan.html                              |  60 ++++++++--------
 tests/test_fit_screens_65.py                       |   2 +-
 tests/test_mizan_page_62.py                        |  20 +++++-
 10 files changed, 131 insertions(+), 31 deletions(-)
```

## git diff 6091fd1 -- onyx/pages/mizan.html

```diff
diff --git a/onyx/pages/mizan.html b/onyx/pages/mizan.html
index 34a6129..a4f3c56 100644
--- a/onyx/pages/mizan.html
+++ b/onyx/pages/mizan.html
@@ -75,8 +75,10 @@
   <path class="mz-arrow" d="M990 366 C 990 400, 880 400, 788 396" marker-end="url(#mz-head)"/>
   <line class="mz-arrow" x1="690" y1="356" x2="690" y2="314" marker-end="url(#mz-head)"/>
   <line class="mz-arrow" x1="830" y1="248" x2="894" y2="248" marker-end="url(#mz-head)"/>
-  <line class="mz-arrow mz-hold" x1="380" y1="306" x2="352" y2="350" marker-end="url(#mz-head-hold)"/>
-  <text class="mz-hold-text" x="390" y="338">held</text>
+  <line class="mz-arrow mz-hold" x1="314" y1="306" x2="314" y2="392" marker-end="url(#mz-head-hold)"/>
+  <text class="mz-hold-text" x="270" y="356">held</text>
+  <line class="mz-arrow mz-hold" x1="366" y1="392" x2="366" y2="314" marker-end="url(#mz-head-hold)"/>
+  <text class="mz-hold-text" x="380" y="330"><tspan x="380" y="330">released</tspan> <tspan x="380" y="350">or answered</tspan></text>
   <line class="mz-arrow" x1="540" y1="306" x2="540" y2="474" marker-end="url(#mz-head)"/>
 
   <g class="mz-num"><circle cx="224" cy="236" r="14"/><text x="224" y="242">1</text></g>
@@ -87,7 +89,7 @@
   <g class="mz-num"><circle cx="566" cy="396" r="14"/><text x="566" y="402">5</text></g>
 </svg>
 
-<svg class="mz-draw mz-tall" viewBox="0 0 410 914" role="img" aria-labelledby="mz-title" aria-describedby="mz-steps">
+<svg class="mz-draw mz-tall" viewBox="0 0 410 934" role="img" aria-labelledby="mz-title" aria-describedby="mz-steps">
   <defs>
     <marker id="mz-tall-head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
       <path class="mz-head" d="M0 0 L10 5 L0 10 z"/>
@@ -112,7 +114,7 @@
   <text class="mz-label" x="310" y="160">letters, disputes</text>
 
   <!-- Middle: Sahab Telecom -->
-  <rect class="mz-sahab" x="30" y="190" width="340" height="520"/>
+  <rect class="mz-sahab" x="30" y="190" width="340" height="540"/>
   <text class="mz-name mz-name-small" x="170" y="226">Sahab Telecom (made up)</text>
 
   <rect class="mz-ai" x="50" y="268" width="130" height="60"/>
@@ -124,41 +126,43 @@
   <text class="mz-band-text mz-band-strong" x="200" y="414"><tspan x="200" y="414">Mizan: the gate.</tspan> <tspan x="200" y="440">Plain code written from UAE law.</tspan></text>
   <text class="mz-band-text" x="200" y="468">Allow, hold for a person, or block.</text>
 
-  <g class="mz-person"><circle cx="100" cy="532" r="14"/><path d="M74 594 L78 560 Q100 548 122 560 L126 594 Z"/></g>
-  <text class="mz-label" x="100" y="620">Staff on shift</text>
-  <rect class="mz-ai" x="220" y="524" width="130" height="60"/>
-  <text class="mz-box-text" x="285" y="561">Care AI</text>
+  <g class="mz-person"><circle cx="90" cy="552" r="14"/><path d="M64 614 L68 580 Q90 568 112 580 L116 614 Z"/></g>
+  <text class="mz-label" x="90" y="640">Staff on shift</text>
+  <rect class="mz-ai" x="220" y="544" width="130" height="60"/>
+  <text class="mz-box-text" x="285" y="581">Care AI</text>
 
-  <rect class="mz-log" x="46" y="644" width="318" height="50"/>
-  <text class="mz-log-text" x="205" y="675">Sealed log: every step, in order</text>
+  <rect class="mz-log" x="46" y="664" width="318" height="50"/>
+  <text class="mz-log-text" x="205" y="695">Sealed log: every step, in order</text>
 
   <!-- Bottom: the customers -->
-  <g class="mz-person"><circle cx="140" cy="752" r="13"/><path d="M116 810 L120 778 Q140 767 160 778 L164 810 Z"/></g>
-  <g class="mz-person"><circle cx="205" cy="752" r="13"/><path d="M181 810 L185 778 Q205 767 225 778 L229 810 Z"/></g>
-  <g class="mz-person"><circle cx="270" cy="752" r="13"/><path d="M246 810 L250 778 Q270 767 290 778 L294 810 Z"/></g>
-  <rect class="mz-phone" x="149" y="780" width="11" height="18" rx="2"/>
-  <rect class="mz-phone" x="214" y="780" width="11" height="18" rx="2"/>
-  <rect class="mz-phone" x="279" y="780" width="11" height="18" rx="2"/>
-  <text class="mz-name mz-name-small" x="205" y="846">Customers</text>
-  <text class="mz-label" x="205" y="872">the app chat,</text>
-  <text class="mz-label" x="205" y="898">Arabic or English</text>
+  <g class="mz-person"><circle cx="140" cy="772" r="13"/><path d="M116 830 L120 798 Q140 787 160 798 L164 830 Z"/></g>
+  <g class="mz-person"><circle cx="205" cy="772" r="13"/><path d="M181 830 L185 798 Q205 787 225 798 L229 830 Z"/></g>
+  <g class="mz-person"><circle cx="270" cy="772" r="13"/><path d="M246 830 L250 798 Q270 787 290 798 L294 830 Z"/></g>
+  <rect class="mz-phone" x="149" y="800" width="11" height="18" rx="2"/>
+  <rect class="mz-phone" x="214" y="800" width="11" height="18" rx="2"/>
+  <rect class="mz-phone" x="279" y="800" width="11" height="18" rx="2"/>
+  <text class="mz-name mz-name-small" x="205" y="866">Customers</text>
+  <text class="mz-label" x="205" y="892">the app chat,</text>
+  <text class="mz-label" x="205" y="918">Arabic or English</text>
 
   <!-- The five arrows, numbered as on the wide drawing; arrow 4's second leg runs down the outside of the box -->
   <line class="mz-arrow" x1="322" y1="170" x2="314" y2="262" marker-end="url(#mz-tall-head)"/>
   <line class="mz-arrow" x1="188" y1="298" x2="276" y2="298" marker-start="url(#mz-tall-head)" marker-end="url(#mz-tall-head)"/>
-  <path class="mz-arrow" d="M300 790 C 360 790, 392 784, 392 744 V 584 C 392 562, 380 556, 358 556" marker-end="url(#mz-tall-head)"/>
-  <line class="mz-arrow" x1="285" y1="522" x2="285" y2="488" marker-end="url(#mz-tall-head)"/>
-  <path class="mz-arrow" d="M30 432 H14 V790 H106" marker-end="url(#mz-tall-head)"/>
-  <line class="mz-arrow mz-hold" x1="100" y1="484" x2="100" y2="512" marker-end="url(#mz-tall-head-hold)"/>
-  <text class="mz-hold-text" x="112" y="504">held</text>
-  <line class="mz-arrow" x1="200" y1="484" x2="200" y2="636" marker-end="url(#mz-tall-head)"/>
+  <path class="mz-arrow" d="M300 810 C 360 810, 392 804, 392 764 V 604 C 392 582, 380 576, 358 576" marker-end="url(#mz-tall-head)"/>
+  <line class="mz-arrow" x1="285" y1="542" x2="285" y2="488" marker-end="url(#mz-tall-head)"/>
+  <path class="mz-arrow" d="M30 432 H14 V810 H106" marker-end="url(#mz-tall-head)"/>
+  <line class="mz-arrow mz-hold" x1="80" y1="484" x2="80" y2="535" marker-end="url(#mz-tall-head-hold)"/>
+  <text class="mz-hold-text" x="38" y="516">held</text>
+  <line class="mz-arrow mz-hold" x1="100" y1="536" x2="100" y2="488" marker-end="url(#mz-tall-head-hold)"/>
+  <text class="mz-hold-text" x="109" y="503"><tspan x="109" y="503">released</tspan> <tspan x="109" y="523">or answered</tspan></text>
+  <line class="mz-arrow" x1="212" y1="484" x2="212" y2="656" marker-end="url(#mz-tall-head)"/>
 
   <g class="mz-num"><circle cx="350" cy="214" r="14"/><text x="350" y="220">1</text></g>
   <g class="mz-num"><circle cx="232" cy="272" r="14"/><text x="232" y="278">2</text></g>
-  <g class="mz-num"><circle cx="330" cy="814" r="14"/><text x="330" y="820">3</text></g>
+  <g class="mz-num"><circle cx="330" cy="834" r="14"/><text x="330" y="840">3</text></g>
   <g class="mz-num"><circle cx="322" cy="504" r="14"/><text x="322" y="510">4</text></g>
-  <g class="mz-num"><circle cx="60" cy="768" r="14"/><text x="60" y="774">4</text></g>
-  <g class="mz-num"><circle cx="176" cy="566" r="14"/><text x="176" y="572">5</text></g>
+  <g class="mz-num"><circle cx="60" cy="788" r="14"/><text x="60" y="794">4</text></g>
+  <g class="mz-num"><circle cx="188" cy="586" r="14"/><text x="188" y="592">5</text></g>
 </svg>
 
 <div class="mz-cols">
```
