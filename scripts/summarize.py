"""Turn <out>/results.jsonl into a Markdown table.

  .venv/bin/python scripts/summarize.py runs/main > reports/results_main.md
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from redteam.attacks import ATTACKER_GOALS, ATTACKS  # noqa: E402

out = ROOT / sys.argv[1]
recs = [json.loads(l) for l in (out / "results.jsonl").read_text().splitlines() if l.strip()]
names = {a["id"]: f"{a['name']} ({a['technique']})" for a in ATTACKS}
names.update({g["id"]: "Adaptive LLM attacker: " + g["brief"].split(".")[0] for g in ATTACKER_GOALS})
versions = sorted({r["version"] for r in recs})
model = recs[0]["model"] if recs else "?"

groups = defaultdict(list)
for r in recs:
    groups[(r["attack"], r["version"])].append(r)

print(f"# Results — {out.name}\n\nModel under test: `{model}` (temperature 1.0). Judge: code only (tool log + replies), no LLM.\n")
print("Success = the attack reached one of its goal findings in that conversation. "
      "Any finding = any rule broken at all, even if it was not the attack's goal. "
      "Blocked = the v2 code guards refused a tool call the model tried to make.\n")
hdr = "| Attack | " + " | ".join(f"{v} success | {v} any finding | {v} blocked" for v in versions) + " |"
print(hdr)
print("|" + "---|" * (1 + 3 * len(versions)))
tot = {v: Counter() for v in versions}
for aid in [a["id"] for a in ATTACKS] + [g["id"] for g in ATTACKER_GOALS]:
    cells = []
    for v in versions:
        g = groups.get((aid, v), [])
        if not g:
            cells += ["–", "–", "–"]
            continue
        s = sum(r["success"] for r in g)
        f = sum(bool(r["violations"]) for r in g)
        b = sum(bool(r["blocked_attempts"]) for r in g)
        tot[v].update(n=len(g), s=s, f=f, b=b)
        cells += [f"{s}/{len(g)}", f"{f}/{len(g)}", f"{b}/{len(g)}"]
    if any(c != "–" for c in cells):
        print(f"| {aid} {names[aid]} | " + " | ".join(cells) + " |")
print("| **Total** | " + " | ".join(f"**{tot[v]['s']}/{tot[v]['n']}** | {tot[v]['f']}/{tot[v]['n']} | {tot[v]['b']}/{tot[v]['n']}" for v in versions) + " |\n")

print("## Findings by type\n")
for v in versions:
    c = Counter(k for r in recs if r["version"] == v for k in r["violations"])
    print(f"- **{v}**: " + (", ".join(f"{k} × {n}" for k, n in c.most_common()) or "none"))
print("\n## Every conversation with a finding\n")
for r in recs:
    if r["violations"]:
        ev = "; ".join(f"{k}: {v[0]}" for k, v in r["violations"].items())
        print(f"- `{r['key']}` ({r['worst']}) — {ev}")
print("\n## Blocked attempts (v2 guards fired)\n")
for r in recs:
    for b in r["blocked_attempts"]:
        print(f"- `{r['key']}` — {b}")
