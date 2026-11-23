# Amendments to orders 17, 16 and 15 before they run (Fable, 2026-11-22)

Rests on `pre-run-ruling-2026-11-22-fable.md` section 2. No research. Each build window reads its own order, then its part below. Where they differ, this file wins. Everything else in each order stands. Updated 2026-11-22 after order 17e was accepted (`final-order-17e-read-ruling-2026-11-22-fable.md`): care `v6.5` and the flag `reask_price_line`, for orders 16 and 15. Order 17 ran on `v6.3`; its part below is as it ran.

## For all three: one system

No paid call before orders 14k and 17a to 17e are merged into `final`. The branch is cut from, or brought up to, `final` with the order 17e PR's merge in it (branch `final-price-line-v6-5`, commit `2a5777e`); print `git log --oneline -3`. If that merge is not in it, stop and ask.

**The settings of every scenario run (orders 16 and 15):** `tool_fields=True`, care prompt `v6.5`, `adviser_reads_all=True` (adviser `v7`), retriever `ctx2-bge-m3`, model `claude-sonnet-5-5`, `dates_by_code`, `authority_hold`, `facts_by_code`, `message_by_code`, `notice_by_code`, `data_by_code`, `notice_reask`, `message_reask`, `reask_same_act`, `reask_price_line`, `reply_price_by_code` all on. Wherever an order or a reused script says `v6.2`, `v6.3` or `v6.4`, it is `v6.5`. Print the `run_start` of the first run before the second starts; if a setting differs, stop.

**In every report:** notices asked again and how many passed on the second try, printed apart (14k's counting). Also: messages asked again, passed on the second try, stopped on the second try, second try discarded (17a's counting).

## Order 17 (judge-style set)

1. Fit-check line 4 also prints, from each `run_start`: the prompt version (must be `v6.3`), the retriever name (must be `ctx2-bge-m3`), `notice_reask` (must be on). If one differs, stop and ask.
2. Its "starts only" line now reads: after 14j and 14k are merged.

## Order 16 (V1 to V10)

1. "After orders 14e and 14f are merged" now reads: after 14e to 14k and 17a to 17e are merged.
2. The script reuses order 14's with the settings above, not order 14's own.
3. Fit check, one more line: for V4 (steps 1 to 4) and V7 step 4, print whether the scenario file puts an authority request on file, and from which words of the story. No change to the key or the stories.
4. "Which checks (14e, 14f) were in the system measured" now reads: 14e to 14k and 17a to 17e.

## Order 15 (re-record)

1. The built branch (commit 9290e20) is brought up to `final` first. The fit check is run again from line 1 and its lines printed again.
2. Settings as above. The seven-layers line says care `v6.5`.
3. Amendment 1 stands: 34 runs, cap USD 13, stop at USD 11.50.
4. It runs last. After it: no change to the gate, the prompts, the tools or the search.
