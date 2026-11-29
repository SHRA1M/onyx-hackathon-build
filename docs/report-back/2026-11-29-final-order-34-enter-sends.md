# Final order 34: Enter sends the message (report-back, Opus, 2026-11-29)

1. On the customer page, Enter now sends the message, the same way the Send button does.
2. Shift and Enter still makes a new line. Nothing is sent while a keyboard is still building a word, or while Send is disabled or hidden.
3. The change is one handler in `onyx/pages/chat.js` (9 lines). No word on the page, no other page, and no staff box changed.
4. The 6 new tests pass, all 6 browser results pass on the mock model, and the full suite has 0 failed (3068 passed). No model call, USD 0.
5. PR against `final` is open, not merged: Iyas tries it on the page first.

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-34-enter-sends-2026-11-29.md`. Branch `final-enter-sends`.

## Fit check (before any change)

1. `git fetch`: the branch is cut from `origin/final` at `53cd520` (the merge of PR #50, order 33).
2. The message box is `<textarea id="message">` (`onyx/pages/customer.html:28`), in `<form id="say-form">`. The form's submit runs `say` (`onyx/pages/chat.js:190` before the change). With an empty box or only spaces, `say` returns and sends nothing (`chat.js:79`). `say` makes no check of the letter limit; the server refuses text over `max_chars` with `too_long` (`onyx/server.py:383`).
3. Tests that read `chat.js`: only `tests/test_server_25a.py:524`, which collects its label keys (`data-text` and `T("...")`). No test pins `chat.js` by its content or hash, so no pinned value changed.

## The change

In `onyx/pages/chat.js`, after the box's `input` handler:

```js
$("message").addEventListener("keydown", (event) => {
  if (event.key !== "Enter" || event.shiftKey || event.ctrlKey || event.altKey || event.metaKey) return;
  if (event.isComposing || event.keyCode === 229) return;
  event.preventDefault();
  if ($("send").disabled || $("send").hidden) return;
  $("say-form").requestSubmit($("send"));
});
```

Enter alone stops the line break and submits the form through the Send button, so `say` runs once with every check it already makes. When Send is disabled or hidden, Enter adds no line break and sends nothing.

## Tests

`tests/test_enter_sends_34.py`, 6 tests, read from the file: 6 passed. They check: one keydown handler, on the message box; Enter, Shift, Ctrl, Alt, Meta; `isComposing` and key code 229; Send disabled and hidden; `preventDefault`, `requestSubmit($("send"))`, and no direct call to `say`; and that `staff.js` has no keydown and no `requestSubmit`.

## The six browser results

The app was started on the mock model: `uv run --with sentence-transformers==6.2.0 python -m onyx serve --out <scratchpad>/logs34 --port 8791` (no `--live`, no `--sandbox`). Without `sentence-transformers` the search refuses to start. Chromium through Playwright 1.57.0, a fresh chat as S1. A "say call" is a POST to `/api/chat/<id>/say`, counted in the browser. The app's run log agrees: the English chat has 4 `session_call` entries and the Arabic chat has 1. The plain mock answers each message with `reply_failed`, which is the mock's normal behaviour.

```
PASS 1: say calls ['hello'], box now ''
PASS 2: after Shift+Enter 0 sent, box held 'line one\nline two'; after Enter say calls ['line one\nline two']
PASS 3: empty box: Enter made 0 say calls, Send click made 0 (both send nothing)
PASS extra (change item 3): composing Enter and key code 229 made 0 say calls, default stopped [False, False]
PASS 4: Send disabled True while the reply was awaited; say calls ['first']; box 'second'
PASS 6: Send click: say calls ['by click']
page errors (en): []
PASS 5: Arabic page (html lang ar): word = the Send label, 5 letters; say calls 1, text equal to the word True, box empty True
page errors (ar): []
6 of 6 passed
```

- Result 3: on an empty box, both Enter and a click on Send send nothing.
- Result 4: the reply was held in the browser so Send stayed disabled. "second" stayed in the box and was not sent.
- Result 5: the Arabic word is the Send button's own label, read from the page at run time and typed with the keyboard. No Arabic word was written into any file.
- The "extra" line is not one of the six. It tests change item 3 (a word still being composed) by firing the two kinds of key event.

After the walk: no onyx serve process.

## Suite

One file per process, 106 files, in four foreground chunks: **3068 passed, 0 failed, 5 skipped, 10 xfailed, 0 errors.** That is order 33's 3062 plus the 6 new tests.

## Diff against `origin/final`

`onyx/pages/chat.js`, `tests/test_enter_sends_34.py`, `CHANGELOG.md`, this report. Nothing else.

## Open questions for hq

1. The browser walk script is not in the repo, because the order's diff list does not allow it. It lived in this session's scratchpad. Should a later order add it under `scripts/`?
2. The engineering rule files each order at `docs/work-orders/`. This order's diff list leaves that file out, so I did not file it. Should it be filed?
