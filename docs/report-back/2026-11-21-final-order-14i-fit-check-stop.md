# Report-back (interim): final order 14i, fit check, stopped

Date: 2026-11-21. Branch `final-sent-by-code`, cut from `final` at `fa3bd1e`. No code changed. No model call, USD 0.
Order: `docs/work-orders/2026-11-21-final-order-14i-sent-by-code.md`.

## In plain words

The fit check confirms what Fable read: the subscriber's name and number leave in the facts, under `subscriber`, and nowhere else. One rule cannot be built as written. Demo subscriber D1 is named "Demo subscriber D1". The order's word rule (each word of the name of three letters or more) makes "subscriber" and "Demo" identifiers. The scrub at send would then rewrite the word "subscriber" in the system prompt (7 times) and in the clauses and facts (64 times) of D1's first call, the JSON key `"subscriber"` included. That changes prompt text, which the order's stop line forbids. Stopped before any change.

## The five fit-check lines

1. S1, mock model, "What plan am I on?": calls `chat-S1-1-care` and `chat-S1-1-care-retry`. In both, `Salem` and `0001` appear only in message 1 (user), in `facts: {"subscriber": {"name": "Salem (synthetic)", "msisdn": "+971 5X XXX 0001 (synthetic)", ...}}`. Not in the system message, not in the tool definitions. As expected.
2. Keys of each `subscriber` record in `gate.DIRECT_IDENTIFIERS`, values with bracketed words dropped: S1 name `Salem`, msisdn `+971 5X XXX 0001`; S2 `Maryam`, `+971 5X XXX 0002`; S3 `Hind`, `+971 5X XXX 0003`; S4 `Khalid`, `+971 5X XXX 0004`; S5 `Noura`, `+971 5X XXX 0005`; D1 `Demo subscriber D1`, `+971 5X XXX 0010`. Keys: `name` and `msisdn` only, as expected.
3. No log event holds the outgoing prompt of a model call. `propose` holds `model_request_id` and `model_response` (the reply); `release_event` holds the released step and record (what code released, not the prompt as built).
4. 23 recorded live-session logs (S1 18, S2 5). Proposals holding the name: `message` 3 (all `runs/.../chat-S1-en.jsonl`, "Hi Salem ..."). Holding the msisdn: 0. No argument code reads for a verdict holds either. No stop.
5. Call paths in a live session: care (`say`), adviser (`ask_adviser`, through `Coordinator.step`), and tdra, data_office, coordinator agents (all built by `Coordinator` with the `GuardedModel`). Each calls `GuardedModel.complete` (agents/base.py:268 and :379 on `self.model`). Retrieval is local Chroma, no provider call. Note: replay swaps in `_Unguarded`, which skips the guard; the build would put the scrub and the log in a shared step so replay writes the same `sent_to_provider` events. No stop.

## Stop: question for hq (`D:\Projects\hq\mizan\ai-for-good-hackathon\`)

D1's name words "Demo" and "subscriber" (line 2) are ordinary words of the prompt. Measured on D1's first care call: "subscriber" 7 times in the system message, 64 times in the user message (clauses, facts key, text); "Demo" once. The order's rule "each word of it of three letters or more, as a whole word" would scrub them all at send, and rule 1's "[removed]" would not be affected, but rule 3 would change prompt text.

Which way?
- (a) Match the name only whole (bracketed words dropped), never word by word, for every subscriber.
- (b) Keep word-by-word matching, but skip a word that is in the outgoing prompt as code wrote it (system message and clauses), so prompt text never changes.
- (c) Keep the rule; D1's name is changed in `demo.json` by a new order (the order forbids editing it here).
- (d) Word-by-word only for words that start with a capital letter in the record and are not "Demo"/"Subscriber": a named list, which the order forbids, so not recommended.

Recommended: (a), since the fixed name is what the order calls "the plainest identifier", and none of S1 to S5 has a second word. One line to the decision is enough.

## A note for the plan, not a stop

The order's "Known and left" says a number written with spaces is not caught. 14h's match (which the order says to reuse) drops spaces and `+`, so "+971 5X XXX 0001" written with spaces is caught; dashes are not. The report-back would keep the order's words and add this correction, unless hq says otherwise.

## Not run

No test, no build, no replay. Fit-check scripts were throwaway, in the session's temp folder.
