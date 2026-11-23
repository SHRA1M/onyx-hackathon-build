# Final order 19: the Sandbox road, report-back (2026-11-23)

- **S1 English on the Sandbox: the road works.** 5 calls, chain intact, replay equal.
- **S1 Arabic on the Sandbox: the road works.** 5 calls, chain intact, replay equal.

Two runs on ITU's Sandbox model (Sonnet 5.5 on Bedrock, Frankfurt; thinking cannot be switched off there). They show the second road works end to end. They are not results and stand beside no figure from our key.

Built on order 19 and its stop-1 answer (`final-order-19-stop-1-answer-2026-11-23-fable.md`, option b). Branch `final-sandbox-road`, from `final` at `a0a754b`. Cost to us USD 0.

## What was built

- `onyx/model.py`: `BedrockMessagesModel` (to `<base>/v1/messages`, Bearer key, `anthropic-version: 2023-06-01`; system messages go to top-level `system`; tools as `{name, description, input_schema}`; `tool_choice` auto; no thinking, no temperature; same `ATTEMPTS` and `RETRY_STATUS`). Replies are turned into the chat-completions shape with `usage`, `provider: "itu-sandbox-bedrock"` and `provider_raw` (the whole reply). `from_sandbox_env()` reads the three `ONYX_SANDBOX_*` names from the process environment only.
- `onyx/runs.py`: `record(provider=None, max_runs=None)`. With the Sandbox provider: source must be live, `max_runs` required and enforced, `from_sandbox_env()`, no `cost.guard`, `provider` on run_start. Any other provider raises. A root that holds runs of a different provider (a missing provider counts as ours) raises, both ways. Everything raises before any model is made or file written.
- `.env.example`: the three Sandbox names with one comment (base URL and model filled in, key empty).
- Skip lists: `sandbox-check-order19` added to `FLAG_SKIP` in `tests/test_final_order_14f.py`, `14g`, `14h`, and `SKIP_ROOTS` in `scripts/gate_lists.py`.
- `tests/test_sandbox_road_19.py` (12 tests: the order's 1 to 6, 5 split in two, the ruling's 8 to 11); `scripts/sandbox_check_order19.py`.

## Checks (done means)

1. Fit check: the five lines are in `2026-11-23-final-order-19-fit-check-stop.md`. Item 4 stopped the build; answered by the stop-1 ruling.
2. Tests: the new file failed first (ImportError on `BedrockMessagesModel`; then 5 record tests failed on the missing `provider` argument), then 12 passed. Full suite before the check: `2718 passed, 5 skipped, 10 xfailed in 816.45s`. After: `2718 passed, 5 skipped, 10 xfailed in 828.75s`.
3. Print `runs/sandbox-check-order19/prints.txt`, sha256 `0053755400230d080a8c0a91f0f07a24b8bb1968d77c06b6398b897dc928a7bb`. `scripts/gate_stops.py`: `onyx/gate.py unchanged: True` (baseline 768 passed, 10 xfailed). `scripts/gate_lists.py --check`: `matches the logs: True`.
4. One CHANGELOG line. PR into `final`, not merged.

## The print, in short (per run, no score)

| | S1 en | S1 ar |
|---|---|---|
| calls | 5 | 5 |
| tokens in / out | 169,967 / 5,769 | 217,006 / 6,952 |
| chain intact | True | True |
| replay equal | True | True |
| replies with a thinking block | 5 of 5 | 5 of 5 |
| tool replies failed and asked again | 0 | 0 |

Each step's verdict is listed in `prints.txt`.

## Things to know

1. **The Sandbox reply names its model `claude-sonnet-5-5`, not `eu.anthropic.claude-sonnet-5-5`.** Seen in the test call. Cost is looked up by run_start's model (`eu.anthropic...`, no price row), so Sandbox runs price as unknown and add nothing to our spend. Test 11 covers this case.
2. **Calls per run: 5 for 6 steps.** Not looked into, because the order allows no comparison with runs on our key and no fix.
3. **Retry messages:** the "failed the check" turn makes two or three user turns in a row. It was not exercised (0 retries in both runs), so the Sandbox has not yet been seen taking it.
4. **Batch timeout 120 s** per call in the script (order 18 used 60 s), because the Sandbox always thinks first. The test call kept 30 s and 2 retries.
5. **Tool definitions:** the only field dropped is the outer `type: "function"` on each definition.
6. **Key:** one short-term key (12 hours), made in the console at Iyas's yes in chat, passed from the clipboard into the run's environment, never printed or written. The clipboard was cleared. Nothing else changed in the account.
7. `onyx/live.py`, `onyx/cost.py`, `onyx/gate.py`, prompts, keys and scenarios: untouched.

## Open questions for hq

None from the build. Notes 2 and 3 are for hq to weigh before any later Sandbox runs (the Sandbox closes 2026-11-28 23:59 CET).
