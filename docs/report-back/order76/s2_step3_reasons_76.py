from onyx import replay_viewer as rv, runs
for lang in runs.LANGS:
    path = rv.source("S2", lang)
    steps = rv._steps(runs._events(path))
    print(f"== S2 step 3 {lang}: {rv._rel(path)}")
    for e in steps[3]:
        if e["action"] != "gate": continue
        verb = (e.get("old_value") or {}).get("verb") or e["entity_id"]
        print(f"-- gate verb {verb}, verdict {e['verdict']}")
        for r in (e["new_value"] or {}).get("reasons", []):
            print(f"   [{r.get('gate')}|{r.get('kind')}] {r.get('text')}")
