# Final order 19: fit check stop (interim, 2026-11-23)

**Stopped at fit check item 4, as the order says.** The spend guard refuses a model id with no price row, so no Sandbox run can start through the normal run path. No code changed, no test written, no call made, no key made. Branch `final-sandbox-road` cut from `final` (at `a0a754b`), empty.

## The five fit-check lines

1. `git log --oneline -3` on `final`: `a0a754b` Wrap 2026-11-23 (order 18), `7a98455` Merge PR #34, `5d39b95` Final order 18. `a0a754b` is in the branch.
2. `tools.definitions` for care (v6.5, dates on): 5 definitions, each `{"type": "function", "function": {name, description, parameters}}`. Only extra field: the outer `type: "function"`, which the new class would drop. Inside `function`: only name, description, parameters.
3. Retry message roles (`onyx/agents/base.py:384` and `:417`): `system`, `user`, then `user` from `_added` when set, then `user` for the "failed the check" line. Only system and user. Note: two or three user turns in a row; the Messages API takes that, but the live check is what proves it.
4. **Spend guard** (`onyx/cost.py:87`): a model id with no row in `model_prices.json` raises `SpendRefused` ("price unknown ... no call made"). `onyx/runs.py:105-107` calls `model_mod.from_env` (our key) and then `cost.guard` before every live run. So `eu.anthropic.claude-sonnet-5-5` is refused. **This is the order's stop.**
5. Places that scan `runs/` for scored figures, where `check-order18` sits on the skip side: `FLAG_SKIP` in `tests/test_final_order_14f.py:36`, `tests/test_final_order_14g.py:36`, `tests/test_final_order_14h.py:37`; `SKIP_ROOTS` in `scripts/gate_lists.py:41`. `sandbox-check-order19` would be added to all four. (Also: `cost.spent_usd` would read the Sandbox logs as live runs with price unknown, adding 0, so our USD 45 cap is not moved.)

## Open questions for hq

1. How should a Sandbox run get past the spend guard, with no price row added? Options I can see: (a) the order-19 script builds the `Coordinator` itself and skips `runs.record` and `cost.guard`, cost USD 0 by definition; (b) `runs.record` gains a provider argument that calls `from_sandbox_env()` and skips the guard for that provider only.
2. Either way, `runs.record` today always calls `from_env` (our key) and has no way to pass `provider` to `run_start`. The order's limits name only the class, its env function, the `provider` field, the skip lists and the tests. Which file may carry the switch: the new script only, or `onyx/runs.py` too?
