# Final order 41: one passcode in front of the whole site (Fable, 2026-12-01)

**AMENDED 2026-12-02: build this together with `final-order-41-v2-site-door-stays-open-2026-12-02.md`, which wins where they differ.**

**Decided by Iyas, 2026-12-01:** nobody opens the online copy without a passcode, the customer page included. Staff keep their own sign-in on top. Fable wrote how.

## The ruling, short

Read for it: `onyx/server.py` (`_handle`, `_cookie`, `sign_in`, the wrong-tries wait, `--public` checks at lines 732 to 744), `docs/serve.md`. Nothing was run. No research behind it: it is a standard browser feature, not a fix for a failure.

**Ruled:**
1. The gate in front of the site is HTTP Basic authentication, done by the server on every request (pages, scripts, fonts, both APIs). The browser shows its own box. So no page gets a new word and no Arabic is written.
2. The passcode is `ONYX_SITE_PASSCODE`, read like `ONYX_STAFF_PASSCODE` (process environment, else `.env`; never a default, never printed, never logged). Any user name is accepted; only the passcode is compared, in constant time.
3. `--public` refuses to start without it (8 characters or more), and refuses when it equals the staff passcode. Without `--public` and with the variable unset, the server behaves as today, so every existing test and walk runs unchanged.
4. Wrong tries use the wait that staff sign-in has: five wrong inside 10 minutes from one address, then a 10-minute wait (status 429, plain text, no page).
5. The staff sign-in is unchanged and still needed for `/staff`, `/adviser` and every staff route. The site passcode is the outer door only.
6. Why two passcodes: the customer one goes on a card for the judges; the staff one never leaves the team.

---

## The order

Repo: `D:\Projects\engineering\onyx-hackathon-build`. Branch `final-site-passcode`, cut from `final` after order 40 is merged there (if it is not, from the head of order 40's branch, PR stacked). Built on Opus. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file, the repo. If something needed is not in them, stop and ask.

**Time:** about 1 hour plus one full suite run (one file per process). Print a line after each numbered step and after each suite file. If the suite prints nothing new for 10 minutes, stop it and report the last line.

### Step 1: fit check, printed before any edit

1. The base and its head. No tracked change.
2. Where `--public` is checked at start, and where a request is first read (`_handle`). The site check goes before everything else there, static files included.
3. Whether the POST origin check and the cookies still work in a browser once Basic authentication is on (they should: the browser resends the header by itself). Say how the walk in step 3 shows it.
4. Every test that starts the server with `public=True`. Listed by name.

### Step 2: the server (`onyx/server.py` only)

- `site_passcode()` beside `staff_passcode()`, same reading order.
- When a site passcode is set: a request without a valid `Authorization: Basic` header gets 401 with `WWW-Authenticate: Basic realm="Mizan demo", charset="UTF-8"` and a one-line plain body. A valid one goes on as today.
- Wrong tries: counted per hashed address in the same structures the staff sign-in uses or in a twin of them; five inside 10 minutes gives 429 for 10 minutes. A request with no header at all is not a wrong try (the browser's first request has none).
- Log: `site_refused` (why: wrong or waiting; the hashed visitor) and, once per address per day, `site_entered`. The passcode and the header are never logged.
- The `server_start` log entry gains `site_passcode_set: true/false`.
- Start checks as ruled in 3 above, each with its own printed line and "not started".

### Step 3: tests and a walk

- New test file `tests/test_site_passcode_41.py`, no model call:
  1. unset, not public: every path as today (one page, one API read);
  2. set: no header gives 401 with the header named above, on `/`, `/staff`, `/static/page.css`, `/api/options`, `/staff/api/me`;
  3. set: the right passcode with any user name passes; a wrong one is 401;
  4. five wrong inside the window: 429; the right passcode during the wait is still 429; after the wait it passes (clock injected, no sleeping);
  5. `--public` with no site passcode, with one under 8 characters, and with one equal to the staff passcode: each "not started";
  6. the passcode is in no log line (search the server log the test wrote);
  7. set, and signed in as staff: a staff route still needs the staff cookie.
- One walk on the mock with the passcode set, in a real browser through the existing walk tooling: enter the passcode once, start a customer chat, send one message, sign in as staff, open the case. Last line printed. If the tooling cannot give Basic credentials, say so and report it as not run.
- One CHANGELOG line. `docs/serve.md`: one line for `ONYX_SITE_PASSCODE`.

## Done means (each run, output in the report-back)

1. `git diff <base> --stat`. Under `onyx/`: `server.py` only. Printed.
2. `onyx/live.py`, `onyx/gate.py`, `live_text.json`, `page_text.json`, the page files and every prompt and rule file: sha256 before and after, equal.
3. The new test file passes; its seven prints shown.
4. **The freeze logs replay equal:** 131 of 131, as order 37's done means 4.
5. **The full suite: 0 failed.** Counts printed. An existing test may be edited only if fit check 4 named it; each edit printed.
6. The walk's last line, or "not run" with the reason.
7. Branch pushed, PR into `final`. **Not merged.**
8. Report-back at `docs/report-back/2026-12-01-final-order-41-site-passcode.md`. It says who answered each stop, by file. Its last lines give, between `//` lines, the one line Iyas runs to set his own site passcode in `.env` through a script that asks for it without showing it (he never hand-edits `.env`), and the start line.

A check that was not run is reported as not run.

## Limits

- No model call. USD 0.
- No page file, no word, no Arabic. `live.py`, the gate, prompts, rules: untouched.
- No user accounts, no per-judge codes, no captcha, no change to the staff sign-in.
- Nothing is deployed anywhere by this order.
- One round.
- Nothing about competitors, the history clean or the old repo goes into any repo file.
- The seven layers of `_reference/llm-agents.md`: all shipped as they are and untouched; identity gains an outer door; trace gains two events.

## Stop and ask when

- The page scripts' own requests fail under Basic authentication in the walk.
- A freeze log does not replay equal.
- `--public` tests need more than the listed edits.
