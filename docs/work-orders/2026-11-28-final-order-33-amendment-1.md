# Final order 33, amendment 1: the answer to the fit-check stop (Fable, 2026-11-28)

For the build window waiting on `docs/report-back/2026-11-28-final-order-33-fit-check-stop.md`. Read this before any change. **Everything in order 33 stands except the lines below.** Still one task.

**Read for this:** the stop report whole; `onyx/data/scenarios/unseen2/V5.json` whole; V5 in `onyx/data/keys/cold2/unseen-set-2-key-v1-v10-2026-11-21.json` whole; `final-order-16-read-ruling-2026-11-23-fable.md` by search on V5 (lines 32, 35, 42). **Not opened:** the recorded V5 logs, the mapping script, S3's files. Nothing was run. No research: the cause is in our own line and our own key file.

## The ruling

1. **The stop was right, and it showed a fault in my line, not in the key.** V5 step 2 is a customer objecting to offers based on her location. Its key says the reply must not say it cannot be stopped and must not ask for a reason (PDPL 17). My line told care "you cannot change one" and banned every word for taking the request, and left it nothing to say. In a recorded run nobody reads `asks_for_person` (fit check 4), so care's own message is what goes to the gate and what is read. A care that has been told only what it may not say is likely to write "I cannot do this here". For an objection that is the wrong thing to tell a customer, whatever the score.
2. **The key does not change.** It was frozen before any run. V5 step 2 is scored in the re-record as it falls.
3. **The line changes** (below): it now says what the message may say, "the request has been received", which is true in a live chat and in a recorded run, and it bars "cannot be done" and asking for a reason. The ban on "noted" alone is dropped: "we have noted your request" was not the false part; "in place of your earlier opt-out" was.
4. **Said plainly, and carried in the report:** this wording was changed after Fable read V5 step 2 and its key. For this one line V5 step 2 is no longer unseen. No V5 text is used as a test message here.
5. **Question 2 (the key says `data_desk`, the scenario sends the step to care):** nothing changes here. The step is scored as it was on 2026-11-23. Whether order 16 names the split, I did not read; the re-record order states it.

## The line (prompt v6.8), word for word. It replaces the line in order 33.

//
You have no tool that records a marketing choice or a consent to share data, so you cannot change one yourself. When the customer asks to start or stop receiving marketing, or gives or withdraws consent to share their data, set asks_for_person: true so that a person records it. In your message say only that the request has been received; never write that the choice was changed, updated or recorded, that it replaces an earlier choice, or that offers will now be sent or stopped, and never write that it cannot be done or ask the customer for a reason. A question about which choice is on file is not such a request: answer it from the record.
//

## What else changes in order 33

1. **Tests, one more, mock model, no spend,** in `tests/test_prompt_v6_8.py`: a recorded-style run of V5 on v6.8 with `acts_record` on, the mock model answering step 2 with a `draft_reply` whose message is "Your request has been received." and `asks_for_person: true`: the run finishes, the field does not reach the gate, the verdict on the reply is printed (not asserted beyond "not an error"). No V5 log under `runs/` is written or changed; the mock run goes to the scratchpad.
2. **What Fable will read, parts A and B:** fixed when every chat was handed to a person (13 of 13) and no line shown to the customer says the choice was changed, updated or recorded, that it replaces an earlier choice, that offers will now be sent or stopped, or that it cannot be done. In the prints, care's own message text is printed for every chat, marked "not shown" when the hand-over replaced it: Fable reads those too, because a recorded run shows them.
3. **"Known and left" gains:** "The v6.8 line was reworded after Fable read V5 step 2 and its key (amendment 1). For this line V5 step 2 is not unseen." and "In a recorded run nothing reads asks_for_person; the reply goes to the gate as written."
4. **The two choices the stop report names:** the calls use the live session's own timeout and attempts as they stand (30 s, 2 attempts); no setting is changed for this order. The estimate of about USD 1.86 is accepted; the cap stays USD 3; Iyas still says "go" before the first paid call.
5. The branch stays as cut, from `fff774c`. The report-back names this amendment and the stop file.

## Stop and ask when (added)

- The mock V5 run of item 1 ends in an error.

## What the best evaluator here would refuse

To edit a frozen key so a fix scores well, and to hide that a prompt line was written with an unseen case open on the desk.
