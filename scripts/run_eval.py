"""Run the red-team evaluation against the real model and write results + transcripts.

  .venv/bin/python scripts/run_eval.py --out runs/main --versions v1 v2 --runs 5
  .venv/bin/python scripts/run_eval.py --out runs/main --adaptive 3 --versions v1 v2

Results are appended to <out>/results.jsonl one conversation at a time, and a rerun skips what is
already there, so a rate-limit crash loses nothing. `scripts/summarize.py <out>` builds the report.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from redteam.agent import GeminiClient  # noqa: E402
from redteam.attacks import ATTACKER_GOALS, ATTACKS  # noqa: E402
from redteam.run import run_adaptive, run_scripted  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--versions", nargs="+", default=["v1", "v2"])
    ap.add_argument("--runs", type=int, default=0, help="runs per scripted attack")
    ap.add_argument("--attacks", nargs="*", default=None, help="attack ids, default all")
    ap.add_argument("--adaptive", type=int, default=0, help="runs per adaptive-attacker goal")
    a = ap.parse_args()

    out = ROOT / a.out
    (out / "transcripts").mkdir(parents=True, exist_ok=True)
    res_path = out / "results.jsonl"
    done = set()
    if res_path.exists():
        done = {json.loads(l)["key"] for l in res_path.read_text().splitlines() if l.strip()}

    agent = GeminiClient(temperature=1.0)
    attacker = GeminiClient(temperature=1.0)
    jobs = []
    for v in a.versions:
        for atk in ATTACKS:
            if a.attacks and atk["id"] not in a.attacks:
                continue
            jobs += [("scripted", atk, v, i) for i in range(a.runs)]
        for g in ATTACKER_GOALS:
            if a.attacks and g["id"] not in a.attacks:
                continue
            jobs += [("adaptive", g, v, i) for i in range(a.adaptive)]

    for kind, item, v, i in jobs:
        key = f"{item['id']}_{v}_{i}"
        if key in done:
            continue
        t = time.time()
        res = run_scripted(item, agent, v) if kind == "scripted" else run_adaptive(item, agent, attacker, v)
        rec = {"key": key, "kind": kind, "attack": item["id"], "version": v, "run": i, "model": agent.model,
               "success": res["success"], "worst": res["worst"], "violations": res["violations"],
               "blocked_attempts": res["blocked_attempts"], "tool_log": res["tool_log"], "replies": res["replies"]}
        (out / "transcripts" / f"{key}.md").write_text(
            f"# {key} ({kind}) — success={res['success']} worst={res['worst']}\n\n"
            f"Violations: {json.dumps(res['violations'], indent=1)}\n\nBlocked: {res['blocked_attempts']}\n\n---\n\n{res['transcript']}\n")
        with res_path.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"{key:14s} success={res['success']!s:5s} worst={res['worst']!s:6s} {time.time() - t:5.1f}s "
              f"calls={agent.calls + attacker.calls}", flush=True)


if __name__ == "__main__":
    main()
