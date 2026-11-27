# Working brief: onyx-hackathon-build

Updated 2026-11-27 (Opus, wrap). Handover for the next session.

## Objective

Run final order 32, the teammate try, on Iyas's go on the evening of 2026-11-28 (start no later than 22:00 Amman).

- Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-32-teammate-try-2026-11-28.md`
- Brief (read whole first): `D:\Projects\hq\mizan\ai-for-good-hackathon\tester-brief-ruling-2026-11-28-fable.md`
- Sheet: `D:\Projects\hq\mizan\ai-for-good-hackathon\tester-sheet-2026-11-28.md`

## Where it stands

- Step 1 (fit check) done 2026-11-27: branch `final` at `e22f5ca` (PR #48 merge) plus wrap commits; no tracked changes; `ONYX_STAFF_PASSCODE` in `.env`: yes.
- The passcode was set by `C:\Users\SUPER\.config\onyx\set-staff-passcode.ps1` (outside the repo; hidden input, asked twice, backs up `.env`, checks with `read_env`). Backup: `.env.bak-2026-11-27-031235`.
- Local `final` had a stale wrap commit (`640381c`, an older copy of `ed9536c`): kept on `backup/final-local-640381c`, `final` reset to `origin/final`.

## Next moves

1. Wait for Iyas's go. Do not start before it.
2. At the go: fresh Sandbox key (saved key made 20:04 UTC 2026-11-26, past 12 h by then), then order step 2: serve with log folder `runs/local/teammate-try-2026-11-28/`, `--visitor-chats 30 --visitor-messages 300`, one test message, reply inside 60 s.
3. Steps 3 to 8 as the order says; report-back `docs/report-back/2026-11-28-final-order-32-teammate-try.md`.

## Notes

- The order touches no repo file but its report-back; no commit is needed for it.
- Sandbox closes 2026-11-29 01:59 Amman. Our key only with Iyas's yes to a USD 5 cap (brief).
