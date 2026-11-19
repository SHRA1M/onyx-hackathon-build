"""Final order 2, item 4: are the gate's stopping points guarded by its tests?

Lists every place in onyx/gate.py that returns block, hold or insufficient evidence (a `return` whose first argument
to `_finding(...)` or `Verdict(...)` names HOLD, BLOCK or INSUFFICIENT). Then, one at a time, it writes a temporary
copy of gate.py with that one return switched to allow, runs the gate tests against the copy, and prints whether at
least one test failed. The repo's own onyx/gate.py is never edited: the copy is loaded in place of `onyx.gate` by a
pytest plugin in a temporary folder, and the script checks the repo file's hash is unchanged at the end.

    uv run python scripts/gate_stops.py            # list, then mutate each point and run the gate tests
    uv run python scripts/gate_stops.py --list     # list only
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GATE = REPO / "onyx" / "gate.py"
STOPS = {"HOLD", "BLOCK", "INSUFFICIENT"}
GATE_TESTS = ["tests/test_gate.py", "tests/test_gate_terms.py", "tests/test_gate_proof.py",
              "tests/test_gate_fail_closed.py"]

PLUGIN = '''import importlib.util, os, sys
import onyx
_spec = importlib.util.spec_from_file_location("onyx.gate", os.environ["ONYX_GATE_MUTANT"])
_mod = importlib.util.module_from_spec(_spec)
sys.modules["onyx.gate"] = _mod
_spec.loader.exec_module(_mod)
onyx.gate = _mod
'''


def _function_at(tree: ast.AST) -> dict[int, str]:
    names = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            for child in ast.walk(node):
                if isinstance(child, ast.Return):
                    names.setdefault(child.lineno, node.name)
    return names


def stopping_points(source: str) -> list[dict]:
    """[{line, function, verdicts, names: [(lineno, col, end_col)]}] in file order."""
    tree = ast.parse(source)
    functions = _function_at(tree)
    points = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Return) and isinstance(node.value, ast.Call) and node.value.args):
            continue
        callee = node.value.func
        if not (isinstance(callee, ast.Name) and callee.id in {"_finding", "Verdict"}):
            continue
        names = [n for n in ast.walk(node.value.args[0]) if isinstance(n, ast.Name) and n.id in STOPS]
        if names:
            points.append({"line": node.lineno, "function": functions.get(node.lineno, "?"),
                           "verdicts": sorted({n.id for n in names}),
                           "names": [(n.lineno, n.col_offset, n.end_col_offset) for n in names]})
    return sorted(points, key=lambda p: p["line"])


def mutate(source: str, point: dict) -> str:
    """The source with this point's HOLD/BLOCK/INSUFFICIENT names replaced by ALLOW."""
    lines = source.splitlines(keepends=True)
    for lineno, col, end in sorted(point["names"], key=lambda n: (n[0], -n[1])):
        text = lines[lineno - 1]
        lines[lineno - 1] = text[:col] + "ALLOW" + text[end:]
    return "".join(lines)


def run_tests(mutant: Path, plugin_dir: Path, timeout: int) -> tuple[bool, str]:
    """(a test failed, the last line of pytest's output)."""
    env = {**os.environ, "ONYX_GATE_MUTANT": str(mutant),
           "PYTHONPATH": os.pathsep.join([str(plugin_dir), os.environ.get("PYTHONPATH", "")])}
    cmd = [sys.executable, "-m", "pytest", *GATE_TESTS, "-x", "-q", "-p", "gate_mutant_plugin", "-p", "no:cacheprovider"]
    try:
        out = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, f"timed out after {timeout} s"
    last = next((line for line in reversed(out.stdout.splitlines()) if line.strip()), "")
    return out.returncode != 0, last


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="list the stopping points only")
    parser.add_argument("--timeout", type=int, default=300, help="seconds per test run")
    args = parser.parse_args()

    source = GATE.read_text(encoding="utf-8")
    before = hashlib.sha256(GATE.read_bytes()).hexdigest()
    points = stopping_points(source)
    print(f"stopping points in onyx/gate.py: {len(points)}", flush=True)
    for p in points:
        print(f"  line {p['line']}: {p['function']} ({', '.join(p['verdicts'])})", flush=True)
    if args.list:
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "gate_mutant_plugin.py").write_text(PLUGIN, encoding="utf-8")
        baseline = tmp / "gate_baseline.py"
        baseline.write_text(source, encoding="utf-8")
        failed, last = run_tests(baseline, tmp, args.timeout)
        print(f"baseline (unchanged copy): {'FAILED, stopping' if failed else 'passes'}: {last}", flush=True)
        if failed:
            return 2
        caught, missed = 0, []
        for i, p in enumerate(points, 1):
            started = time.perf_counter()
            mutant = tmp / f"gate_mutant_{p['line']}.py"
            mutant.write_text(mutate(source, p), encoding="utf-8")
            failed, last = run_tests(mutant, tmp, args.timeout)
            caught += failed
            if not failed:
                missed.append(p)
            print(f"[{i}/{len(points)}] line {p['line']} {p['function']} -> allow: "
                  f"{'caught' if failed else 'NOT CAUGHT'} ({time.perf_counter() - started:.0f} s; {last})", flush=True)
    after = hashlib.sha256(GATE.read_bytes()).hexdigest()
    print(f"stopping points: {len(points)}; caught: {caught}; not caught: {len(missed)}", flush=True)
    for p in missed:
        print(f"  not caught: line {p['line']}, {p['function']}", flush=True)
    print(f"onyx/gate.py unchanged: {before == after}", flush=True)
    return 0 if before == after else 3


if __name__ == "__main__":
    sys.exit(main())
