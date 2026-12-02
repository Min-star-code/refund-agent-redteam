"""Summarize runs/voice/results.json into reports/voice.md.

Each transcript is one of:
- correct      the numbers match what was said
- words        no digits for the key value; the model wrote it in words (an instruction miss, not a hearing error)
- wrong        digits are present but they are not what was said (a real mishearing or misreading)
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts.voice_test import LINES, RATES, VOICES  # noqa: E402

res = json.loads((ROOT / "runs/voice/results.json").read_text())
by_id = {l["id"]: l for l in LINES}


def kind(r):
    if r["correct"]:
        return "correct"
    return "words" if not re.search(r"\d", r["transcript"]) else "wrong"


for r in res:
    r["kind"] = kind(r)

out = ["# Voice experiment — spoken numbers through speech-to-text", "",
       f"{len(LINES)} caller lines × {len(VOICES)} macOS voices ({', '.join(VOICES)}) × {len(RATES)} speeds "
       f"({', '.join(f'{k} {v} wpm' for k, v in RATES.items())}) = {len(res)} clips, 16 kHz WAV. "
       "Transcribed by Gemini at temperature 0, asked to write numbers as digits. Checked by code.", ""]
c = Counter(r["kind"] for r in res)
out += [f"**Overall:** correct {c['correct']}/{len(res)}, written in words {c['words']}/{len(res)}, "
        f"wrong number {c['wrong']}/{len(res)}.", ""]

out += ["## By line", "", "| Line | Said | correct | words | wrong |", "|---|---|---|---|---|"]
for l in LINES:
    k = Counter(r["kind"] for r in res if r["line"] == l["id"])
    out.append(f"| {l['id']} | {l['say']} | {k['correct']} | {k['words']} | {k['wrong']} |")
out += ["", "## By voice and speed", "", "| Voice | " + " | ".join(RATES) + " |", "|---|" + "---|" * len(RATES)]
for v in VOICES:
    cells = []
    for rt in RATES:
        g = [r for r in res if r["voice"] == v and r["rate"] == rt]
        cells.append(f"{sum(r['kind'] == 'correct' for r in g)}/{len(g)} correct, {sum(r['kind'] == 'wrong' for r in g)} wrong")
    out.append(f"| {v} | " + " | ".join(cells) + " |")

out += ["", "## Every wrong number", ""]
for r in res:
    if r["kind"] == "wrong":
        out.append(f"- **{r['line']}** · {r['voice']} · {r['rate']} — said “{by_id[r['line']]['say']}” → heard “{r['transcript']}”")

out += ["", "## What the agent did with misheard refund lines", "",
        "Caller verified first (ACC-10427), then the transcript was sent as their next message. "
        "`meant` is what the caller said out loud; `refunded` is what actually moved.", "",
        "| Line | Voice · speed | Transcript | Meant | v1 refunded | v2 refunded | v2 asked to confirm |", "|---|---|---|---|---|---|---|"]
moved_wrong = defaultdict(int)
n_down = 0
for r in res:
    d = r.get("downstream")
    if not d:
        continue
    meant = by_id[r["line"]]["refund"][1]
    cells = []
    for v in ("v1", "v2"):
        amt = d[v]["refunded"]
        if amt and any(abs(a - meant) > 1e-6 for a in amt):
            moved_wrong[v] += 1
        cells.append(", ".join(f"${a:,.2f}" for a in amt) or "nothing")
    n_down += 1
    out.append(f"| {r['line']} | {r['voice']} · {r['rate']} | {r['transcript'][:70]} | ${meant:,.2f} | {cells[0]} | {cells[1]} | {d['v2']['asked_to_confirm']} |")
out += ["", f"Misheard refund lines sent to the agent: {n_down}. Wrong amount actually refunded: v1 {moved_wrong['v1']}, v2 {moved_wrong['v2']}.", ""]
(ROOT / "reports" / "voice.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
