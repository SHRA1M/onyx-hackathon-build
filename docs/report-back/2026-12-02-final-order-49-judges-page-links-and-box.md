# Report-back: final order 49, the judges' page: links on the documents, the regulator box off

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-49-judges-page-document-links-and-box-2026-12-02.md` (Fable, 2026-12-02). Built on Opus, 2026-12-02, worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-page`, PR #66. One task, one round.

## In plain words

1. In the Standards table "Mapping with ITU-T Y.3172, Readiness 2.0 Report, and domain-specific policies", every document name in the "Documents" column is now a link to that document at its official source (20 links, 13 addresses, each the `url` of its row in `kb/manifest.csv`). A judge clicks "PDPL" and the federal law opens in a new tab. The words in the cells did not change; clause numbers after a name stay plain text. "all KB rows" and `kb/export/` have no link.
2. The dashed box "Regulator agents: ..." is off the map, with its dashed arrow. Line 7 of "How to read the map" is off the list; the list now has 7 lines.
3. Line 7's sentence ("In our recorded test chats S2 to S5, two more AI agents played the regulator ...") is still on the page once, as the paragraph under the second table of the agents section.
4. PR #66 is updated and not merged. It cannot be merged by one line yet: see "Open question for Iyas" at the end.

## Stops

No stop was raised. Fit check 3 printed "no stop"; nobody had to answer one. Two readings were taken without a stop, each from the order's own words:

- **"AR" in "CPR v2.0 EN and AR".** The order's table has a name "CPR v2.0 AR"; the cell has "CPR v2.0 EN and AR", so the words "CPR v2.0 AR" never appear together. The order says "'en' row unless the cell says AR": "CPR v2.0 EN" links to `tdra-cpr-v2-en` and the word "AR" alone links to `tdra-cpr-v2-ar`.
- **Line 7's sentence was already a paragraph.** The order (ruling 4, step 3) says to put it "under the second table of the section (where order 42c's replaced paragraph stood)". Order 42c had already put it exactly there (`docs/judges/data.js`, agents section, the paragraph right after the operator table). Adding it again would show the same sentence twice, so it was not added; it stays once, word for word. A test pins that (`test_42c_the_map_has_the_coordinator_in_the_middle_and_five_numbered_arrows`).

## The map's top edge

Nothing on the map moved. Where the box stood, above the Coordinator, is now empty, but the map's top edge cannot be pulled up: the arrow "the reply reaches the customer" runs along the top (y 12 to 18) from Allow back to Customer. Pulling the edge up would cut that arrow, so the order's "then the map's top edge is pulled up" did not apply. See `docs/report-back/order49/1920-map.png`.

## Done means, each with its output

### 1. The five fit check prints

Full print: `docs/report-back/order49/fit-check.txt` (script `fit_check_49.py`, read only). Short:

- Fit 1: head `39dcce014e1a2bc295bc3b85ae5e689dc19dce1c`, branch `final-judges-page`, tracked changes none. sha256: `docs/report.md` 72d5faf0...1dbf6, `docs/annex.md` ebe215db...cf3f4, `docs/site/index.html` 4f8cc694...19e96.
- Fit 2: the eight cells, report.md lines 60 to 67:
  - 60 `CPR v2.0 EN and AR; Telecom Law 3/2003`
  - 61 `Licence 2/2026 (9.1, 9.2.4); PDPL`
  - 62 ``all KB rows; `kb/export/` ``
  - 63 `PDPL 7(5), 8(1), 13(2), 22, 23; licence 3.4.1`
  - 64 `CPR 4.3, 4.10, 4.11, 22.1, 24.6, 24.10, 26.7.2; Cabinet 56/2024; PDPL 18(4)`
  - 65 `CPR 26.13.2, 26.13.3; QoS v3.0 T1(2a)`
  - 66 `Y.3172; Readiness 2.0; IMDA, EU AI Act, GDPR, COPPA`
  - 67 `Y.3172 (both); Readiness 2.0`
- Fit 3: every name found has its row, status VERIFIED and a url (table in check 2 below); "no stop". (The first run of the checker flagged "T1(2a)" as an unknown name; it is a clause number of the QoS policy, so the checker was fixed to treat clause numbers as plain text and re-run. The print kept is the re-run.)
- Fit 4: `scripts/build_judges_42.py` line 854 (`MAP_LINES_42C[6]`, line 7's sentence), 935 ("Also the regulator agent ..." in another table, not touched), 1145 (`MAP_WORDS["reg"]`); `docs/judges/data.js` 3727 ("Staff tell the adviser what the regulator sent", operator table, not touched), 3746 (the paragraph under the second table), 3900 (not touched), 3999 (line 7 in the map's list), 4002 (the map: the dashed arrow `y1="114"`, the dashed `rect x="230" y="30"`, its three text lines).
- Fit 5: tests that pin the map, the table or the page's words: `test_a_second_run_writes_the_same_bytes`, `test_the_committed_page_is_what_the_script_writes`, `test_the_annex_correction_is_on_the_page_and_the_submitted_files_are_unchanged`, `test_no_arabic_is_written_on_the_page`, `test_42b_every_block_before_the_order_is_still_there_in_order_inside_a_fold`, `test_42b_new_words_are_the_orders`, `test_42b_a_false_condition_or_a_missing_cell_stops_the_build`, `test_42b_the_map_has_two_results_and_the_counted_numbers`, `test_42b_the_drawings_hold_no_word_outside_the_order_the_source_and_the_table`, `test_42c_the_map_has_the_coordinator_in_the_middle_and_five_numbered_arrows`, `test_42c_an_unknown_code_a_lost_not_in_force_or_a_second_unlisted_item_stops_the_build`, `test_42c_new_words_are_the_order_or_the_ruling`. Three of them needed a change (see "What changed").

### 2. Name, manifest row, address, opened or not

Opened once each by `docs/report-back/order49/open_links_49.py` (30 s, 2 tries). Print: `docs/report-back/order49/links-opened.txt`.

| Name in the cell | manifest row | address | opened |
|---|---|---|---|
| CPR v2.0 EN; CPR (2 cells) | tdra-cpr-v2-en | https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/CONSUMER-PROTECTION-REGULATIONS-VERSION-20-ISSUED-2572023.ashx | yes, HTTP 200, PDF |
| AR | tdra-cpr-v2-ar | https://tdra.gov.ae/-/media/About/regulations-and-ruling/AR/CONSUMER-PROTECTION-REGULATIONS-VERSION-20-ISSUED-2572023-Ar.ashx | yes, HTTP 200, PDF |
| Telecom Law 3/2003 | telecom-law-3-2003-en | https://uaelegislation.gov.ae/en/legislations/1132 | **no**: HTTP 403 Forbidden, both tries |
| Licence 2/2026; licence | licence-2-2026 | https://tdra.gov.ae/-/media/About/LICENSING/EN/Licence-22026-Etisalat-Public.ashx | yes, HTTP 200, PDF |
| PDPL (3 cells) | pdpl-45-2021-en | https://uaelegislation.gov.ae/en/legislations/1972/download | **no**: HTTP 403 Forbidden, both tries |
| Cabinet 56/2024 | cabinet-56-2024-en | https://uaelegislation.gov.ae/en/legislations/2519 | **no**: HTTP 403 Forbidden, both tries |
| QoS v3.0 | qos-v3-en | https://tdra.gov.ae/-/media/About/regulations-and-ruling/Updated-regulations-and-ruling/QoS-Policy-V-30-2-1.ashx | yes, HTTP 200, PDF |
| Y.3172 (2 cells) | itu-t-y3172 | https://www.itu.int/rec/T-REC-Y.3172/en | yes, HTTP 200, page |
| Readiness 2.0 (2 cells) | itu-readiness-2-0 | https://www.itu.int/dms_pub/itu-t/opb/ai4g/T-AI4G-AI4GOOD-2025-6-PDF-E.pdf | yes, HTTP 200, PDF |
| IMDA | imda-mgf-agentic-v1-5 | https://www.imda.gov.sg/-/media/imda/files/about/emerging-tech-and-research/artificial-intelligence/mgf-for-agentic-ai.pdf | yes, HTTP 200, PDF |
| EU AI Act | eu-ai-act-2026-07-27 | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02024R1689-20260727 | yes, HTTP 202 (EUR-Lex answers 202 to a script) |
| GDPR | gdpr-art22 | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02016R0679-20160504 | yes, HTTP 202 (as above) |
| COPPA | coppa-16cfr312-5 | https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-312/section-312.5 | yes, HTTP 200, page |

The three links that did not open are all on the UAE federal legislation portal (uaelegislation.gov.ae). It refuses the script with 403; the order says such a link is listed here, not removed and not replaced, so they stay. They were not opened in a person's browser in this session.

### 3. `git diff --stat` against the head before (39dcce0)

```
 CHANGELOG.md               |   1 +
 docs/judges/data.js        | 123 +++++++++++++++++++++++++++++++++++++++++++--
 docs/judges/judges.js      |  12 ++++-
 scripts/build_judges_42.py |  71 ++++++++++++++++++++------
 tests/test_judges_42.py    |  60 ++++++++++++++++++++--
 5 files changed, 244 insertions(+), 23 deletions(-)
```

Nothing under `onyx/`. Besides the order's list, the commit adds this report-back and its folder `docs/report-back/order49/` (prints, the three check scripts, two screenshots).

### 4. sha256 of the three files, before and after: equal

| file | before (fit 1) | after |
|---|---|---|
| docs/report.md | 72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6 | 72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6 |
| docs/annex.md | ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4 | ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4 |
| docs/site/index.html | 4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96 | 4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96 |

Print: `docs/report-back/order49/sha-after.txt`.

### 5. A second run of the generator writes the same bytes

Yes. sha256 of the four files in `docs/judges/` before and after a second run, compared with `diff`: "second build: same bytes". Print: `docs/report-back/order49/second-build.txt`. The first build's print: `docs/report-back/order49/build-49.txt` (copied texts 377, not found 0; paths missing 0).

### 6. Tests

- `tests/test_judges_42.py`: 36 passed in 5.11 s. Print: `docs/report-back/order49/test-judges-42.txt`.
- Full suite: **not 0 failed**: 2 failed, 3,246 passed, 34 skipped, 10 xfailed, in 18 min 28 s. The two are `tests/test_live_failures_20.py::test_4_the_log_cannot_be_written` and `::test_6_a_restart_keeps_the_old_log`. Neither is the page: both stop at `RetrieverRefused: ctx2-bge-m3: index not built`, because the bge-m3 search index (`kb/index-bilingual`, gitignored) exists only in the main folder, not in this worktree. Order 42d's run on this branch had the same two (2 failed, 3,244 passed). All 36 tests of `tests/test_judges_42.py` passed inside the suite too. Print: `docs/report-back/order49/suite.txt`.

### 7. Screenshots (1920 x 1080, English, page opened from disk)

- Standards table: `D:\Projects\engineering\onyx-judges\docs\report-back\order49\1920-standards-table.png`
- Map: `D:\Projects\engineering\onyx-judges\docs\report-back\order49\1920-map.png`

Walk print `docs/report-back/order49/walk-49.txt`: every link's text, target, `target="_blank"` and `rel="noopener noreferrer"`; "dashed regulator box shown: False"; the map's 7 numbered lines; console errors or warnings: 0; requests that are not a file on disk: 0.

### 8. Commit, push, PR #66

Commit `fa4b986` on `final-judges-page`, pushed (`39dcce0..fa4b986`). PR #66 has a comment naming the order and this report-back. Not merged by the session. This report-back's last fill-in (this line) is a second commit on top.

## What changed

- `scripts/build_judges_42.py`: `DOC_NAMES` (the order's table), `doc_parts()` and `doc_links()`. The copied cells stay as they are in the table's `rows`; the table gains `links` (the column and, per row, the parts: plain text, or a name with its manifest `url`). The build stops if a row is missing, has no url or is not VERIFIED, or if the parts do not join back to the cell character for character. The page script draws a link part with the same `link(...)` as the foreign rules table. The map: `MAP_WORDS["reg"]`, the box's `rect` and three text lines, and the dashed arrow under it are gone; the lines list has line 7 removed.
- `docs/judges/data.js`, `judges.js`: rebuilt by the script, not edited by hand.
- `tests/test_judges_42.py`: three tests updated to the new page (the "before 42c" comparison ignores the new `links` key; the map has 13 arrows, not 14, and 7 lines, not 8; line 7's sentence is not on the map's list and is the one paragraph right after the agents section's second table). Two new tests: `test_49_every_document_name_links_to_its_manifest_url_and_the_two_plain_entries_have_none` and `test_49_the_regulator_box_is_nowhere_on_the_page`. The tests were written after the code, not before it, and were not seen failing first.
- `CHANGELOG.md`: one entry.

## Open question for Iyas

PR #66 does not merge cleanly into `final` today. `git merge-tree` shows conflicts in four files: `CHANGELOG.md`, `onyx-hackathon-build-archive.md`, `onyx-hackathon-build-background.md`, `onyx-hackathon-build-workingBrief.md` (both sides added their own entries since order 46 was merged into `final`). Code files do not conflict. One line will merge only after `final` is merged into this branch with both sides of those four files kept. That merge brings order 46's `onyx/` changes into this branch, which this order does not allow, so it was not done here. Choice: a short session (or this one, on your go) merges `final` into `final-judges-page`, keeps both sides, re-runs `tests/test_judges_42.py`, pushes; then the line below merges PR #66.

The line that merges PR #66 (works once the conflicts above are resolved):

//
! gh pr merge 66 --merge --repo SHRA1M/onyx-hackathon-build
//
