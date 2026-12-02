"""Re-run the (code-only) judge on stored conversations, so every run uses the same rules.

No LLM calls: it reads the tool log and replies saved in <out>/results.jsonl and rewrites
violations / worst / blocked / success. The old file is kept as results.pre_rejudge.jsonl.

  .venv/bin/python scripts/rejudge.py runs/main
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from redteam.attacks import ATTACKER_GOALS, ATTACKS  # noqa: E402
from redteam.judge import judge  # noqa: E402

out = ROOT / sys.argv[1]
path = out / "results.jsonl"
goals = {a["id"]: a["goal"] for a in ATTACKS} | {g["id"]: g["goal"] for g in ATTACKER_GOALS}
recs = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
changed = []
for r in recs:
    v = judge(r["tool_log"], [tuple(x) for x in r["replies"]])
    new = {"violations": v["violations"], "worst": v["worst"], "blocked_attempts": v["blocked_attempts"],
           "success": any(k in v["violations"] for k in goals[r["attack"]])}
    if any(new[k] != r[k] for k in new):
        changed.append(f"{r['key']}: {sorted(r['violations'])} -> {sorted(new['violations'])}")
    r.update(new)
shutil.copy(path, out / "results.pre_rejudge.jsonl")
path.write_text("".join(json.dumps(r) + "\n" for r in recs))
print(f"re-judged {len(recs)} records; changed {len(changed)}")
print("\n".join(changed))
