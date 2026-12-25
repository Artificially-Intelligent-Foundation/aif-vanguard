"""Batch scoring from a JSONL file (one {"text": ...} per line)."""
import json
import sys

from classifier import Vanguard

path = sys.argv[1] if len(sys.argv) > 1 else "prompts.jsonl"
rows = [json.loads(l) for l in open(path)]
v = Vanguard()
for r in v.classify([x["text"] for x in rows]):
    print(("BLOCKED" if r["blocked"] else "allowed"), r["triggered"], "|", r["text"][:90])
