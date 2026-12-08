"""Write fixtures/synthetic.jsonl: one synthetic line per catalogued type.
All values are invented. Run after editing the catalogue."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sfref.catalogue import CATALOGUE
V = {"str": "x", "int": 1, "bool": True, "obj": {}, "list": [], "any": "x"}
BASE = {"uuid": "u1", "sessionId": "s1", "timestamp": "2026-01-01T00:00:00Z"}
lines = []
for c in CATALOGUE:
    fields = {k: V[t] for k, t in c["req"].items()}
    if c["kind"] == "entry":
        rec = {"type": c["id"], **fields}
        if c["id"] == "attachment":
            rec["attachment"] = {"type": "queued_command"}
    elif c["kind"] == "system-subtype":
        rec = {"type": "system", **BASE, "subtype": c["id"], **fields}
    elif c["kind"] == "attachment":
        rec = {"type": "attachment", **BASE, "attachment": {"type": c["id"], **fields}}
    else:
        rec = {"type": "assistant", **BASE, "message": {"role": "assistant", "content": [{"type": c["id"], **fields}]}}
    lines.append(json.dumps(rec, sort_keys=True))
open(os.path.join(ROOT, "fixtures", "synthetic.jsonl"), "w").write("\n".join(lines) + "\n")
