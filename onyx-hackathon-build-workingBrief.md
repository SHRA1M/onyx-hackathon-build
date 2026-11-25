# Working brief: onyx-hackathon-build

Updated 2026-11-26 (Opus, wrap). Handover for the next session.

## Objective

None open here. Final order 26 is finished and merged (PR #41, `final` at `22c42dc`). The next session starts from `final` and waits for an order from hq.

## What hq is writing (per `final-order-26-read-ruling-2026-11-26-fable.md`)

1. Order 25b: the customer sentences, plus two items from the order-26 read. (a) C8: after the sale is carried out, the last line shown still says "Please complete the OTP"; no line says the bundle was added. Its fit check confirms it on `final` first. (b) The complaint acknowledgement is one language when the record says unknown; ruled for now: both languages, the message's first.
2. The reach run (its own order, 2026-11-27): it also counts how often care proposes a sale on a question that only asks (C1 twice, C2 once in order 26's chats).

## Things to know

- Sandbox runs: key from `C:\Users\SUPER\.config\onyx\sandbox-key.txt` (made 21:41 UTC 2026-11-25, good until about 09:41 UTC 2026-11-26 at most). Launch with `uv run --with sentence-transformers==6.2.0`. Sandbox closes 2026-11-28 23:59 CET.
- A dead launch of a check run goes to `runs/<check-folder>/_died/`, never `runs/_failed/`.

## Other open (hq)

- Order 25a fit check 4: `runs/local/` is read by five walkers; a local run breaks the suite.
- GitHub Actions not starting since 2026-11-25 (billing): Iyas checks "Billing & plans".
