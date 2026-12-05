"""Final order 76, done means 1 and 3: print the chain of named steps, with replay_viewer.chain (the page's own function).
usage: uv run python docs/report-back/order76/chains_76.py   No model call. SYNTHETIC operator, subscribers and numbers."""
from onyx import data, modeldown, replay_viewer as rv, runs

NAMED = [("S2", 3, "en"), ("S2", 3, "ar"),
         # order 75's open question 1: the seven steps with no "what happened next" line
         ("S3", 3, "en"), ("S3", 3, "ar"), ("S5", 6, "en"), ("S5", 6, "ar"), ("S5", 3, "ar"), ("S4", 2, "ar"),
         ("S4", 3, "ar")]

for sid, n, lang in NAMED:
    scenario = data.load_scenario(sid)
    steps = rv._steps(runs._events(rv.source(sid, lang)))
    sender = next(s["from"] for s in scenario["steps"] if s["n"] == n)
    items = rv.chain(steps[n], sender, rv.STEP_LINES[(sid, n)], f"{sid} step {n} {lang}")
    print(f"== {sid} step {n} {'English' if lang == 'en' else 'Arabic'} ({len(items)} lines)")
    for i, it in enumerate(items, 1):
        print(f"{i}. {it['text']}")
