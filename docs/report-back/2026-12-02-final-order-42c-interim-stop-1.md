# Order 42c, interim: stop 1 at the fit check (2026-12-02)

**Interim.** Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42c-judges-page-iyas-look-2-2026-12-02.md`.
Branch `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`, head `0582634`. Built on Opus.

**What was run:** step 1 (fit check) only. **Nothing was edited**: no change to `scripts/build_judges_42.py`,
`docs/judges/`, or any test. Full print of items 1 to 4: `docs/report-back/order42c/fit-check-1-to-4.txt`.

**Why it stopped:** the order's stop line "anything here disagrees with the repo". Step 4 (the foreign rules table)
reads two things from `kb/manifest.csv` that the repo does not hold as the order expects. Two questions below. Steps 2,
3 and 5 have no stop.

## The two questions for hq

### Question 1: the bold country or body. The `jurisdiction` column holds no country names.

The order: "the country or body in bold (from `jurisdiction`, or `issuer` where the row is not a country: EU, ITU, ETSI,
3GPP, a UAE free zone)".

The repo: `jurisdiction` holds only four values: `UAE`, `UAE-free-zone`, `foreign`, `international`. Every foreign
rule's row reads `foreign`. The country is in another column, `country`, as a code: `SG`, `EU`, `US`, `CA`, `ES`,
`GB-WLS`, `GB`, `DE`, `QA`, `SA`, `IN`, `KW`, `KR`; ITU rows read `international`; the free-zone rows read `UAE`. Two
rows that the order calls bodies carry a country code: `3gpp-ts-28-535-v19` (`EU`, issuer "ETSI / 3GPP") and
`etsi-gs-zsm-009-1-v1-1-1` (`EU`, issuer "ETSI").

Recommended: the bold word comes from `country`, written as the full name by a fixed table of these 13 codes in the
script (`EU` reads "European Union", `GB-WLS` reads "Wales", `US` reads "United States", and so on). Where the row is a
body (`international`, `UAE-free-zone`, or an issuer naming ETSI or 3GPP), the bold word is the `issuer` (for example
"ITU-T (SG21)", "DIFC (Dubai)", "ADGM Board of Directors", "ETSI / 3GPP"). The country names are new words on the page:
they need hq's yes.

Other ways: (b) the `issuer` for every item ("IMDA Singapore", "Maine Legislature", "Welsh Ministers", "Ofcom"); no new
words, but some items then show no country.

### Question 2: 27 foreign items have no manifest row by the build's current link.

The build finds a foreign rule's manifest row through `kb/local-sources.json` (the file named in `gaps.json`). For 27
items (10 files) that link finds nothing. Found by hand:

- 8 documents have a manifest row whose `document_id` equals the file's name without `.txt`:
  `saudi-cst-user-protection-552-1445-en`, `india-trai-tccrr-2012`, `india-trai-tccrr-4th-amendment-2026`,
  `qatar-cra-ccpr-2024`, `qatar-decree-law-16-2010-ar`, `maine-1500-dd`, `3gpp-ts-28-535-v19`,
  `etsi-gs-zsm-009-1-v1-1-1`.
- `kb/sources/global/canada-ola-part-iv.txt` (gap-10, s. 22, 26, 27): no row of that name. Row `ca-ola-s22-27`
  ("Official Languages Act (Canada) ... ss. 22 to 27 (extract)") has the same url as the file's `Source:` line.
- `kb/sources/global/gdpr-art28-3-art45.txt` (gap-5, Art 28(3)(a) and Art 45(1)): **no manifest row**. The nearest,
  `gdpr-art12-28-33`, holds Article 28 but not Article 45; its url is the same EUR-Lex page as the file's `Source:` line.

Recommended: link by `local-sources.json` first, then by file name equal to `document_id` (8 documents). Canada:
`ca-ola-s22-27` (same url, sections 22 to 27 hold 22, 26, 27). GDPR 28(3)/45: shown as plain text, no link, no bold
country from a row (or "European Union" if hq says so), and listed in the report-back, as the order does for a row with
no `url`.

## Fit check, the rest

1. Head `0582634` on `final-judges-page` (after `32d9bab`), no tracked change. sha256:
   - `72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6` `docs/report.md`
   - `ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4` `docs/annex.md`
   - `4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96` `docs/site/index.html`
2. Texts with the gap figure: six (Gaps: list items 2 and 3, the short line, the "10 of 14" tile; Figures: row 5
   "Gaps: 10 of 14 flagged ..." and row 14, column 3 "It finds 10 of 14 on its own ..."). Figures row 14 is the sweep
   row: its columns 1 and 2 ("14 of 14, none missed / 6 ...") are the sweep figure too. Full text in the print.
3. Tiles: 14, listed in the print.
4. Foreign table: every UAE clause's row has a `url`; every foreign item's `status` is `VERIFIED`. DATASHEET
   (`kb/DATASHEET.md:16`), word for word: "VERIFIED: text on disk, sha256 matches."
5. The map (no code change under `onyx/`, `scripts/`, `tests/` since `32d9bab`):
   - (a) yes. `onyx/live.py:442` makes the `Coordinator`; each typed message is `self.coordinator.step(step)`
     (`onyx/live.py:657`).
   - (b) the agent's own plain code, not the coordinator: `Agent.run` calls `self.retrieve(text)` and
     `self.mandate_chunks()` (`onyx/agents/base.py:304-305`; `retrieve` at `:245-246`, the fixed lists at `:248`). No
     chat-model call in either. Note: the search ranks with an embedding model, `ctx2-bge-m3`
     (`onyx/live.py:90`, `onyx/retrieval.py:339-354`). So arrow 2 lands on the Care AI box.
   - (c) yes. The care model is sent the given clauses (`onyx/agents/base.py:305`, `:310`, tools path `:307`); the gate
     returns insufficient evidence when the quote is not 20+ characters word for word in a cited clause
     (`onyx/gate.py:1286-1289`), and the cited clause must be among those given (`onyx/coordinator.py:625`,
     `onyx/gate.py:3-5`).
   - (d) yes. Every proposal goes to `_gate` (`onyx/coordinator.py:624-626`); the customer sees the AI's words only for
     an allowed act, else a fixed sentence (`onyx/live.py:697-719`). Code's own fixed lines (the first line, a no-act
     sentence, a complaint reference) are not AI suggestions and pass no gate.
   - (e) yes. Release, gate verdict and every act are log events (`onyx/coordinator.py:731`, `:818`).
   - (f) 42b's (c), (f), (h) still true: no code change since `32d9bab`; care and adviser are the only live steps; hold
     and block open a case (`onyx/live.py:707-708`, `:714`), open cases are the staff page's list
     (`onyx/server.py:302`).

## Limits, repeated

Touches only the named files; never `runs/` or the keys; no model call, no paid run; nothing pushed; owner of any
failure is Iyas.
