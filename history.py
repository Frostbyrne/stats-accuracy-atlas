"""Append one line per run (versions + scores) to history.jsonl."""
import json, sys
D = json.load(open(sys.argv[1]))
row = {"date": D["generated"], "libs": {L["key"]: {"version": L["version"], "core_good": L["core_good"], "n_core": L["n_core"],
                                                  "core_bad": L["core_bad"]} for L in D["libs"]}}
with open(sys.argv[2], "a") as f:
    f.write(json.dumps(row) + "\n")
