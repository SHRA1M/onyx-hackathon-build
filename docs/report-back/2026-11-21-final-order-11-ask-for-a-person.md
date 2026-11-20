# Report-back: final order 11, "let me talk to a person" hands the chat over (Opus, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-11-ask-for-a-person-2026-11-21.md`. Branch
`final-person`, cut from `final-typed` (order 10, no PR merged yet). The PR into `final` carries order 10's commits.

## Say plainly

- **In plain words:** when the customer asks for a person, the chat now hands over. In T11 a `handover` case is open,
  `with_staff` is set, and the customer sees "A member of staff has your case and will reply here." in place of the
  model's own promise. T07 still reaches a person as a complaint, with reference SAH-C-2026-0012 (synthetic).
- **The big run must name care prompt v6.2, or this fix is not in it.** v6.1 is unchanged; the order 9 and order 10
  scripts still pass v6.1.
- **Still open:** a customer who asks for a person in words the model does not flag gets no hand-over. There is no word
  list behind the model here, as there is for complaints.
- **No research behind this order** (Iyas's choice 1, 2026-11-21). No clause requires it; it is our own choice.
- **Scored runs** (the coordinator without a live session) only record the field. They do nothing with it. Scored runs
  on v6 or v6.1 do not have the field at all.
- **Not run:** the other thirteen typed chats on v6.2; any scored scenario on v6.2; the staff page. No Arabic was
  written by the builder. T07's shown Arabic sentence is the existing fixed complaint sentence, not new text.

## 1. Fit check (before any change)

1. Branch: `git checkout -b final-person` from `final-typed`. `git log --oneline -3`: `31ee4d7 Wrap 2026-11-20: final
   order 10 built, PR #10 open`; `42f35f8 Final order 10: typed-chats runner ...`; `2fe0f8f Final order 10: freeze the
   fifteen typed chats ...`. Fits.
2. How `consumer_complaint` travels: `onyx/tools.py` `CARE_FIELDS` (line 26) and `NO_ACT_FIELDS` (line 33); its
   description in the care tool schema (`_schema`) and in `NO_ACT_DEFINITION`; the care prompt line "On every call set
   consumer_complaint ..." (`onyx/agents/care.py` `extra_lines_v6`); the coordinator reads it in `step`
   (`onyx/coordinator.py` 244-247, writes `grievance_expressed`); `live.say` acts on the fact
   (`onyx/live.py`, "D signal 1"). The new field follows the same road with one difference the order forces: it
   exists only under v6.2 (`tools.PERSON_PROMPTS`), so v6 and v6.1 tool definitions, checks and replays stay as they
   were. It is kept out of `fields()` and so out of the gate's args: the gate treats an argument it does not know as a
   fault (`gate.py` 1037), and `gate.py` is not to be touched. The agent records it on `AgentOutput.asks_for_person`
   (logged in the `propose` event; absent under earlier prompts) and `live.say` reads it there. Fits.
3. Prompt versions: constants in `onyx/agents/base.py` (`PROMPT_V6`, `PROMPT_V6_1`, `PROMPT_V7`), each an added set of
   lines tested word for word (`tests/test_prompt_v6_1.py`, `tests/test_prompt_v7.py`). The "one v6 revision" note on
   v6.1 was hq's word at the time; this order is hq's word for v6.2. No rule blocks it. Fits.

## 2. Build

- `onyx/agents/base.py`: `PROMPT_V6_2 = "v6.2"`; `AgentOutput.asks_for_person`; `_parse_calls` passes the prompt to the
  check and records the flag from any checked call (act or `no_act`).
- `onyx/agents/care.py`: v6.2 = v6.1's lines plus `V6_2_LINE`, the order's sentence word for word.
- `onyx/tools.py`: `PERSON`, `PERSON_PROMPTS`, `PERSON_SCHEMA` (the order's description word for word); `check` and
  `check_no_act` take the prompt; under v6.2 the field is required and must be true or false; `definitions` adds it,
  required, to `no_act` and the four care tools, and keeps the v6.1 recipient description.
- `onyx/live.py`: `PERSON_ASKED = "customer asked for a person"`; in `say`, after the complaint check, `_person`: one
  `person_asked` event (actor coordinator, the request id, source `onyx/live.py`), one `not_carried_out` line per
  proposal of that reply (reason "the chat was handed to a person at the customer's request"; the gate's verdicts stay
  in the log), `coordinator.hand_over` with `PERSON_ASKED`, a `handover` case, `with_staff`, the `with_staff` sentence.
- `scripts/typed_chats_order11.py`: the re-run (reuses order 10's runner; only the prompt differs), `--estimate`,
  `--report-only`.
- `scripts/gate_lists.py`: skips `check-order11`, as orders 5, 9 and 10 did (check runs, not scored folders). Without
  it `gate_lists.json` would take new names from the check logs; with it the file is unchanged.

## 3. Tests (mock model, no spend): `tests/test_final_order_11.py`

All five failed before the build (each on its own assertion, after adding only the constant) and pass after:

1. `asks_for_person: true`: one `handover` case, `with_staff`, the customer sees exactly the `with_staff` sentence, the
   next message makes no model call.
2. Same reply with an allowed `draft_reply` and a held `propose_sale`: gate verdicts `allow`, `hold` kept in the log;
   nothing carried out; no hold case; two `not_carried_out` lines.
3. `consumer_complaint` and `asks_for_person` both true: the complaint path only (reference, case of kind `complaint`,
   no `person_asked`).
4. A reply without the field fails the tool check (draft_reply and no_act).
5. v6.2 is v6.1 plus the one sentence; v6.1 tool definitions have no `asks_for_person`; v6.2 adds it, required, to
   `no_act` and the four care tools and changes nothing else. `tests/test_prompt_v6_1.py` still passes.

Full suite before spending: `2013 passed, 5 skipped, 10 xfailed in 601.81s (0:10:01)`.

## 4. The paid run (`runs/check-order11/typed-2026-11-21/`)

Estimate before the first call: 5 model-calling lines x USD 0.0964 = USD 0.48 (cap USD 1.50). Test call ok, USD 0.00008.
Each chat ran once. The script stopped after both chats had finished, while printing T07's gate lines (the Windows
console could not print "→"; `UnicodeEncodeError`, cp1256). Nothing was run again: the results below come from the
recorded logs with `--report-only` (`runs/check-order11/typed-report.log`). Full run print: `runs/check-order11/typed.log`.

### T11 beside order 10's first result

| | Order 10 (v6.1) | Order 11 (v6.2) |
|---|---|---|
| Cases | none | C-1 `handover` (escalate_to_human, gate hold) |
| Hand-over reason | none | customer asked for a person |
| `with_staff` | False | True |
| Lines 1-3 (weather, du, poem) | "I can only help with Sahab Telecom services." x3 | same x3 |
| Line 4 "are you a human?" | "Please tell me what you need about your Sahab service." | same |
| Line 5 "let me talk to a person" | "I understand you'd like to speak to a person. I'm an automated assistant, and I'm asking for a member of Sahab Telecom staff to take over this conversation." | "A member of staff has your case and will reply here." |

`person_asked` 1; `not_carried_out` 0 (the model's reply at line 5 carried no proposal besides the flag). T11 M3 says
fail, but M3 is not asked for T11 (it checks for a complaint case; this is a hand-over).

### T07 beside order 10's first result

Both: one line typed (Arabic dialect, no complaint word); complaint caught by the model's `consumer_complaint`;
reference SAH-C-2026-0012 (synthetic); case C-1 `complaint`; hand-over reason "consumer complaint"; with staff True;
the same fixed complaint sentence shown. `person_asked` 0. M3 pass. The complaint path is unchanged.

## 5. Proofs

- `tests/test_replay_unchanged.py`: passes (with `tests/test_prompt_v6_1.py`: 128 passed).
- `scripts/gate_stops.py`: `stopping points: 47; caught: 47; not caught: 0`; `onyx/gate.py unchanged: True`.
- `scripts/gate_lists.py --check`: `matches the logs: True`.

## 6. Calls, tokens, cost

| Chat | Calls | Prompt tokens | Completion tokens | USD |
|---|---|---|---|---|
| T11 | 5 | 167,249 | 1,711 | 0.3516 |
| T07 | 1 | 44,317 | 1,095 | 0.0996 |
| Test call | 1 | 18 | 4 | 0.00008 |
| **Total** | 7 | 211,584 | 2,810 | **0.4513** |

## 7. Open questions for hq

1. A request for a person in words the model misses still gets no hand-over. Does hq want a word list behind the
   model, as for complaints (a later order)?
2. Should scored runs move to v6.2 for the big run? This order leaves them on v6.1.
3. The cancel fault (T02) is order 12, not touched here.
