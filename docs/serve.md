# Run the demo server on the laptop (final order 25a)

1. Set a staff passcode in `.env` (gitignored) as `ONYX_STAFF_PASSCODE=...`; without one the staff page refuses every sign-in.
2. Start it on the mock (no model call): `uv run --with sentence-transformers==6.2.0 python -m onyx serve` (the search index needs that package; the warm-up prints its two times).
3. Open `http://127.0.0.1:8000/` for the customer's chat and `http://127.0.0.1:8000/staff` for the staff page.
   The third address, `http://127.0.0.1:8000/adviser`, is the adviser desk (final order 40): signed-in staff ask the adviser alone, on a customer file they pick.
4. `--live` uses our key (costs money), `--sandbox --out runs/<folder>` the ITU Sandbox; logs go to `runs/local/app/` unless `--out` says otherwise.
5. `ONYX_SITE_PASSCODE` in `.env` (8 characters or more, not the staff one) puts the browser's passcode box in front of the whole site; after one right entry the browser is not asked again for 30 days. `--public` refuses to start without it (final order 41).
6. It listens on this laptop only; `--public` needs a passcode of 12 characters or more and is refused on the Sandbox. Stop it with Ctrl+C.
7. `ONYX_JUDGE_KEY` in `.env` (24 characters or more, not the staff or the site passcode) is the secret in the judges' link `<address>/j/<key>`; it is never printed or logged (final order 50 v2).
8. `--judges N` (0 to 30, default 0) turns the judges' link on: a phone that opens it is signed in as staff under the next free name "Judge 1" to "Judge N", gets the door pass, and lands on `/mizan`; every chat counts those names as on shift. Without it, or with 0, the link does not exist. It refuses to start without a fit `ONYX_JUDGE_KEY`.
9. The QR picture of the link: `uv run --no-project --with segno==1.6.6 python scripts/make_judge_qr.py --url <the site's address> --out <a folder outside the repo>` makes the key in `.env` if there is none (backing the file up first) and writes `mizan-judges-qr.svg` and `mizan-judges-qr.png` there. The picture is a secret: it stays out of the repo.
