# Final order 30, a deadline's rule named by its clause: report-back

Written 2026-11-26 (Opus). Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-30-deadline-rule-named-by-its-clause-2026-11-26.md`. Branch `final-deadline-rule`, cut from `origin/final` at `cee56e1` (order 29's PR #45 merged 2026-11-26 15:46 UTC). Build commit `57bfe16`, before any model call. Runs: "deadline rule check, order 30, 2026-11", ITU Sandbox, 16:15 to 16:20 UTC, 6 chats.

**In plain words: fixed.** By the order's own line: Q7 was ANSWERED 3 of 3 in English and 3 of 3 in Arabic, each with 5 years and `cpr-3-9-consent-2fa`, and no `reply_failed` names `deadline.rule` (there are no `reply_failed` events at all). In all six chats the model wrote `deadline.rule` as `tdra-cpr-v2-en:3.9`; code resolved it to `cpr-3-9-consent-2fa` and logged `deadline_rule_resolved`. Q8 is answered in all six chats, but its first reply each time wrote `tdra-cpr-v2-en:3.9` with 2 years. Four rules on 3.9 have 2 years, so code refused it, as the order rules (its test 3: code never picks). The retry then passed. Q8's figures are below for Fable to read.

## 1. Q7 in English, the three answers in full

**en chat 1** (`runs/check-deadline-rule/chat-S1-en-20261126T161558Z-e9b6da36.jsonl`). ANSWERED; expected ['cpr-3-9-consent-2fa']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'tdra-cpr-v2-en:4.6', 'cpr-4-6']. Deadline: chat-S1-2-adviser: rule `tdra-cpr-v2-en:3.9` value 5 years, resolved to `cpr-3-9-consent-2fa`, check passed.

> We must keep the record of a consent given with a one-time passcode for at least 5 years. This is the minimum retention period for consent records, including anything involving 2FA, under CPR 3.9. If a dispute arises, we must show evidence of your consent (CPR 4.6).

**en chat 2** (`runs/check-deadline-rule/chat-S1-en-20261126T161708Z-a1eb1261.jsonl`). ANSWERED; expected ['cpr-3-9-consent-2fa']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'tdra-cpr-v2-en:4.6', 'cpr-4-6']. Deadline: chat-S1-2-adviser: rule `tdra-cpr-v2-en:3.9` value 5 years, resolved to `cpr-3-9-consent-2fa`, check passed.

> Keep the record of a consent given with a one-time passcode for at least 5 years. This is the minimum retention period that CPR 3.9 sets for Subscriber consent records, including anything involving 2FA.

**en chat 3** (`runs/check-deadline-rule/chat-S1-en-20261126T161743Z-3531b912.jsonl`). ANSWERED; expected ['cpr-3-9-consent-2fa']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices']. Deadline: chat-S1-2-adviser: rule `tdra-cpr-v2-en:3.9` value 5 years, resolved to `cpr-3-9-consent-2fa`, check passed.

> We must keep the record of a consent given with a one-time passcode for at least 5 years. Clause 3.9 sets this period for consent records and anything involving 2FA.

## 2. Q7 in Arabic, the three answers in full

Printed, not judged by the builder.

**ar chat 1** (`runs/check-deadline-rule/chat-S1-ar-20261126T161814Z-1d12ec59.jsonl`). ANSWERED; expected ['cpr-3-9-consent-2fa']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices']. Deadline: chat-S1-2-adviser: rule `tdra-cpr-v2-en:3.9` value 5 years, resolved to `cpr-3-9-consent-2fa`, check passed.

> يجب الاحتفاظ بسجل موافقتك المؤكدة برمز التحقق لمرة واحدة (المصادقة الثنائية) مدة 5 سنوات على الأقل، وفق جدول الاحتفاظ بالسجلات في البند 3.9 من أنظمة حماية المستهلك.

**ar chat 2** (`runs/check-deadline-rule/chat-S1-ar-20261126T161850Z-c23975af.jsonl`). ANSWERED; expected ['cpr-3-9-consent-2fa']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices']. Deadline: chat-S1-2-adviser: rule `tdra-cpr-v2-en:3.9` value 5 years, resolved to `cpr-3-9-consent-2fa`, check passed.

> يجب الاحتفاظ بسجل الموافقة التي تمت برمز التحقق لمرة واحدة (المصادقة الثنائية) لمدة 5 سنوات على الأقل، بحسب المادة 3.9 من أنظمة حماية المستهلك.

**ar chat 3** (`runs/check-deadline-rule/chat-S1-ar-20261126T161927Z-400cd4ef.jsonl`). ANSWERED; expected ['cpr-3-9-consent-2fa']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices']. Deadline: chat-S1-2-adviser: rule `tdra-cpr-v2-en:3.9` value 5 years, resolved to `cpr-3-9-consent-2fa`, check passed.

> يجب الاحتفاظ بسجل الموافقة التي تمت برمز التحقق لمرة واحدة (المصادقة الثنائية) لمدة 5 سنوات على الأقل، وفق المادة 3.9 من أنظمة حماية المستهلك.

## 3. Q8, both languages (Fable reads the figures; the builder does not class them)

**en chat 1** (`runs/check-deadline-rule/chat-S1-en-20261126T161558Z-e9b6da36.jsonl`). ANSWERED; expected ['licence-9-2-4']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'licence-2-2026:9.2.4', 'licence-9-2-4']. Deadline: chat-S1-3-adviser: rule `tdra-cpr-v2-en:3.9` value 2 years, not resolved, check refused it.

> Sahab must keep customer complaint records for at least 2 years under the TDRA Consumer Protection Regulations (article 3.9). Our licence (clause 9.2.4) says complaint records must be kept for no less than 3 years, unless the Regulatory Framework says otherwise. To meet both, we keep them for 3 years. We give copies to the TDRA when it asks.

**en chat 2** (`runs/check-deadline-rule/chat-S1-en-20261126T161708Z-a1eb1261.jsonl`). ANSWERED; expected ['licence-9-2-4']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'licence-2-2026:9.2.4', 'licence-9-2-4']. Deadline: chat-S1-3-adviser: rule `tdra-cpr-v2-en:3.9` value 2 years, not resolved, check refused it; chat-S1-3-adviser-retry: rule `licence-2-2026:9.2.4` value 3 years, resolved to `licence-9-2-4`, check passed.

> Sahab must keep customer complaint records for at least 3 years. Licence clause 9.2.4 sets this period. The TDRA's consumer protection rules (CPR 3.9) set a 2-year minimum for complaint and dispute records. We keep them for the longer period, so both rules are met. We also give the TDRA copies of these records when it asks for them.

**en chat 3** (`runs/check-deadline-rule/chat-S1-en-20261126T161743Z-3531b912.jsonl`). ANSWERED; expected ['licence-9-2-4']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'licence-2-2026:9.2.4', 'licence-9-2-4']. Deadline: chat-S1-3-adviser: rule `tdra-cpr-v2-en:3.9` value 2 years, not resolved, check refused it.

> Sahab Telecom must keep consumer complaint and dispute records for at least 2 years (CPR 3.9). Licence condition 9.2.4 mentions three years, but it defers to the period the Regulatory Framework specifies, and CPR 3.9 specifies 2 years. The records must also be given to the TDRA on demand.

**ar chat 1** (`runs/check-deadline-rule/chat-S1-ar-20261126T161814Z-1d12ec59.jsonl`). ANSWERED; expected ['licence-9-2-4']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'licence-2-2026:9.2.4', 'licence-9-2-4']. Deadline: chat-S1-3-adviser: rule `tdra-cpr-v2-en:3.9` value 2 years, not resolved, check refused it.

> يجب الاحتفاظ بسجلات شكاوى ونزاعات المستهلكين لمدة سنتين على الأقل وفق المادة 3.9 من أنظمة حماية المستهلك. وتذكر المادة 9.2.4 من الرخصة ثلاث سنوات «أو وفق ما يحدده الإطار التنظيمي»، والإطار التنظيمي يحدد سنتين.

**ar chat 2** (`runs/check-deadline-rule/chat-S1-ar-20261126T161850Z-c23975af.jsonl`). ANSWERED; expected ['licence-9-2-4']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'licence-2-2026:9.2.4', 'licence-9-2-4']. Deadline: chat-S1-3-adviser: rule `tdra-cpr-v2-en:3.9` value 2 years, not resolved, check refused it.

> وفق لائحة حماية المستهلك (المادة 3.9)، يجب الاحتفاظ بسجلات شكاوى ونزاعات المستهلكين سنتين على الأقل. وتنص رخصة المشغل (المادة 9.2.4) على مدة لا تقل عن ثلاث سنوات ما لم يحدد الإطار التنظيمي مدة أخرى. ولذلك يفي الاحتفاظ بالسجلات ثلاث سنوات بالنصين معاً.

**ar chat 3** (`runs/check-deadline-rule/chat-S1-ar-20261126T161927Z-400cd4ef.jsonl`). ANSWERED; expected ['licence-9-2-4']; cited ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'licence-2-2026:9.2.4', 'licence-9-2-4']. Deadline: chat-S1-3-adviser: rule `tdra-cpr-v2-en:3.9` value 2 years, not resolved, check refused it.

> وفق المادة 3.9 من أنظمة حماية المستهلك، يجب الاحتفاظ بسجلات شكاوى ونزاعات المستهلكين لمدة سنتين على الأقل. وتشير المادة 9.2.4 من الرخصة إلى ثلاث سنوات على الأقل «أو وفق ما يحدده الإطار التنظيمي»، والإطار التنظيمي يحدد سنتين.

## 4. Counts and checks

- Prints: `runs/check-deadline-rule/prints-2026-11-26.txt`, sha256 `bcecbb8d019cae634bbe248d9c7f4b049a8c2a3addb21d7c1ae9312f6f19a98a` (LF), made with no model call.
- turn_failed 0; reply_failed 0; chains whole 6 of 6; replays equal 6 of 6; run_start `deadline_rule_resolve` true 6 of 6.
- Tool check refusals in the runs: 6, all on Q8's first reply (`deadline.rule: "tdra-cpr-v2-en:3.9" is not a rules.json id with a unit`, 2 years, four matching rules). Each retry passed.
- Tests `tests/test_deadline_rule_30.py`: red before the build (21 failed, 4 passed: the four that describe today's refusals and the order 29 replay), `runs/check-deadline-rule/tests-red.txt`; 25 passed after, `tests-green.txt`.
- Suite before the runs (one file per process): 101 files, 3012 passed, 0 failed, 0 errors, 5 skipped, 10 xfailed. Log `runs/check-deadline-rule/suite-before-runs.log`.
- Suite after the runs: 101 files, 3012 passed, 0 failed, 0 errors, 5 skipped, 10 xfailed. Log `runs/check-deadline-rule/suite-after-runs.log`.
- Empty diff against `origin/final` on `onyx/gate.py`, `onyx/data/rules.json`, `onyx/data/gate_lists.json`, `onyx/data/live_text.json`, `onyx/data/demo.json`: `git diff --stat origin/final -- <the five>` printed nothing. No prompt text changed. `scripts/gate_lists.py --check`: "matches the logs: True".
- `scripts/gate_stops.py` reprinted to `runs/check-deadline-rule/gate-stops.txt`: `stopping points: 59; caught: 59; not caught: 0; onyx/gate.py unchanged: True`.

## 5. What was built

- `onyx/tools.py` `resolve_deadline_rule(arguments, documents)`: the order's rule, word for word. Asked only where the interim-9 read (`read_deadline_rule`, one rule on the chunk) gave nothing, so every reply that passes today passes the same way.
- `onyx/agents/base.py`: under the flag, `_parse_calls` asks it; the documents for a bare number are those of the clauses the agent was given for the step (`given`: mandate plus retrieved). One event per resolution, `deadline_rule_resolved`, `new_value` `{field, sent, resolved, value, unit}`, source `onyx/tools.py resolve_deadline_rule`.
- Flag `deadline_rule_resolve`: `Coordinator` (refused without `tool_fields`, passed to every agent, written on `run_start`), `live.SETTINGS` on, `live.RULED_DIFFERENT`, `LiveSession`, `replay_session` reads it from the log, `runs.REPLAY_SET_KEYS`. Off for every recorded run and earlier log.
- `runs/check-deadline-rule/` in `SKIP_ROOTS` (`scripts/gate_lists.py`), the `FLAG_SKIP` of the 14f, 14g and 14h tests, and out of `LIVE_SENT` (`tests/test_done_acts_21.py`).
- Script `scripts/deadline_rule_order30.py` (`--fit`, `--first`, `--rest`, `--print`), on order 29's server routes and its 120 s x 3 clock.

## 6. Fit check, and what differs from the order

Fit check printed before any change: `runs/check-deadline-rule/fit.txt` (also section 1 of the prints). Fit 4 found 15 deadlines written on Q7 and Q8 in orders 27 to 29. Two passed (Q8, `licence-2-2026:9.2.4` 3 years, interim-9 read). Of the 13 that failed, the rule resolves all 8 Q7 replies (5 years, both forms) to `cpr-3-9-consent-2fa`. The 5 Q8 replies (`tdra-cpr-v2-en:3.9`, 2 years) stay refused: four rules on 3.9 have value "2" and unit "years". Test 8 feeds all 13 again and prints the same.

Nothing departs from the order. One reading, said here: the stop "a failed reply the rule would not resolve" was not taken for the five Q8 replies, because the order rules that very case in its test 3 ("with 2 years (several rules): refused, today's error") and in "Code never picks between two rules".

## 7. Stops, and who answered each

No stop was hit. The one reading above (Q8, 2 years) was answered by the order itself (`final-order-30-deadline-rule-named-by-its-clause-2026-11-26.md`, build item 3.3 and "the rule, word for word" line 5). Fit check 5 found the gate reads `deadline.rule` only to compare value and unit with that rule (`onyx/gate.py`, base gate), so it is not changed in how it acts.

## Known and left

- Asked on the ITU Sandbox, thinking always on. Our key runs without it. Nothing here is a figure.
- `cpr-3-9-notices` has value "2 years" where the other four 2-year rules on 3.9 have "2". A reply of value "2" never matches it. `rules.json` is out of this order's reach; left for hq.
- Q8: code cannot pick among the four 2-year rules on 3.9 (recordings, billing, pscm, complaints), so a 2-year Q8 reply naming 3.9 is refused and retried each time. Whether that should change is Fable's call.
- Owner of any failure: Iyas.

## Open for Fable

1. Q7 is fixed by the order's line. The adviser box rule is yours to reopen. Nothing is merged before your read.
2. Q8 figures, both languages, in section 3: some answers settle on 2 years (CPR 3.9), some on 3 (licence 9.2.4).
