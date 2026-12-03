# Final order 41 v2: the site passcode, and the door stays open once you are in (Fable, 2026-12-02)

**Decided by Iyas, 2026-12-02** (`iyas-decisions-after-46-look-2026-12-02.md`, items 17, 20): one passcode at the door of the whole online site, so the public address is not open to anyone. Staff sign-in stays on top of it. **Once a person is in, the site stays open: it must not ask again after a short time.** The customer side has no sign-in of its own.

**The one task:** build order 41 (`final-order-41-site-passcode-2026-12-01.md`, same folder) with the changes below. Order 41 was never built; this file and that file together are the order. Where they differ, this file wins.

**Not started until PR #63 and PR #64 are merged into `final`** (order 47): they change `onyx/server.py`.

## The ruling, short

Read for it: order 41; `repo-facts-for-orders-2026-12-02-opus.md` (hq, same folder), parts E, F and H. Nothing was run. No research behind it: a browser cookie beside a browser passcode box, on code that works.

1. **Order 41's door stands:** the browser's own passcode box (HTTP Basic), checked by the server on every request.
2. **New: after one right passcode the server gives the browser a door pass, a cookie that lasts 30 days.** A request that carries a valid pass is let in without the passcode box. Why: a browser keeps the typed passcode only until it is closed, and phones drop it sooner. With the pass, a judge's or presenter's browser is asked once.
3. **The pass is made from the passcode itself** (a keyed hash, below), so the server keeps no list, a restart does not lock anyone out, and changing the passcode ends every pass at once.
4. **The pass opens the door only.** It is not a staff sign-in. `/staff`, `/adviser` and every staff route still need the staff cookie, as order 41 ruled.
5. **Base and branch:** new worktree, cut from `origin/final` (the adviser desk is in it by then), not stacked on order 40's branch.

---

## The order

New worktree `D:\Projects\engineering\onyx-server`, branch `final-site-passcode`, cut from the head of `origin/final`. The repo's own Python by its full path. `kb/index-bilingual` is copied in from the main folder before the suite (it is not in git). Built on Opus, in a fresh session. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file; order 41; the facts file named above; the repo. If something needed is not in them, stop and ask.

**Time:** about 1.5 hours plus one full suite run (one file per process). Print a line after each numbered step and after each suite file. If the suite prints nothing new for 10 minutes, stop it and report the last line.

### Changes to order 41

**Step 1, fit check, one more print:**

5. Head of `origin/final`; that the merges of PR #63 and #64 are in it, each by its commit. If one is missing: stop. How `_handle` adds a cookie to a reply today (`_cookie`, part E of the facts file), and whether a cookie can be added to the reply of any path, static files included.

**Step 2, the server, added:**

- The pass: cookie name `onyx_door`. Value: the hex of HMAC-SHA256 with the site passcode's bytes as the key and the fixed text `onyx-door-v1` as the message. Attributes: `Path=/`, `HttpOnly`, `SameSite=Lax`, `Max-Age=2592000` (30 days), and `Secure` when `--public`, as `_cookie` does.
- When a site passcode is set, a request passes the door when it carries a valid `Authorization: Basic` header **or** a valid `onyx_door` cookie. The cookie is compared in constant time. A wrong or stale cookie is not a wrong try: the request is treated as one with no pass (401 with the header, so the browser asks).
- A reply to a request that passed by the header and carries no valid pass sets the cookie.
- The pass's value is never logged. `site_entered` stays once per hashed address per day, whichever way the door was passed.
- With no site passcode set, no cookie is set and nothing is checked: the server behaves as today.

**Step 3, tests, added to `tests/test_site_passcode_41.py`:**

8. after one request with the right passcode, the reply sets `onyx_door` with the five attributes above (`Secure` only when public);
9. a request with that cookie and no header passes on `/`, `/static/page.css`, `/api/options`; `/staff/api/me` with it still answers "not signed in";
10. a cookie made from another passcode, an empty one and a cut one: each gets 401 with the header, and none is counted as a wrong try (the sixth such request is still 401, not 429);
11. the server restarted with the same passcode: the old cookie passes; restarted with a new passcode: it does not;
12. the cookie's value is in no log line.

**The walk, added:** after the passcode is typed once and the customer chat has one message, the browser is closed and opened again on the same profile; the page opens with no passcode box. Last line printed. If the tooling cannot keep a profile, say so and report that step as not run.

**Done means, changed:**

- 2 stays (the hashes), with `onyx/server.py` the only file under `onyx/` that changes.
- 3: twelve prints, not seven.
- 7: before the push, `origin/final` is merged into the branch if it has moved. PR into `final`. **Not merged.**
- 8: the report-back is `docs/report-back/2026-12-02-final-order-41-v2-site-door.md`.

**Limits, added:**

- The pass opens the door only. No change to the staff sign-in, its cookie or its 8 hours.
- No page file, no word, no Arabic.
- The seven layers of `_reference/llm-agents.md`: all shipped as they are and untouched; identity gains an outer door; trace gains two events. No call to a model is added.

**Stop and ask when, added:**

- A cookie cannot be set on the reply of a static file without changing how static files are served.
- A browser in the walk does not send the pass back on the page scripts' own requests.
