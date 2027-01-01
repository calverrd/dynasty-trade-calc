"""model-facts.js for Python: the hit marks, tier lines and years, from the one file every page reads.

A builder asks for its own set by name, so the switch to 2.0 (the "use" line) never changes what an old model is fit on:
    from model_facts import facts, tiers
    facts("one", "prospect")["WR"]["hit"]        # 14
    tiers("one", "prospect", "TE")               # [{"name": "Blue Chip", "min": 50, "max": 100}, ...]
"""
import json
import os
import re

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model-facts.js")
POS = ("WR", "RB", "TE", "QB")


def read(text):
    """The JSON between the file's two marks, its // notes left out."""
    a, b = text.split("/* facts */"), text.split("/* end */")
    if len(a) != 2 or len(b) != 2:
        raise ValueError("model-facts.js: the facts need one /* facts */ and one /* end */")
    return json.loads(re.sub(r"(?m)\s+//[^\"\n]*$|\s+// .*$", "", a[1].split("/* end */")[0]))


def load(path=PATH):
    with open(path, encoding="utf-8") as fh:
        F = read(fh.read())
    for s in ("one", "two"):
        F[s]["young"] = F[s]["rookie"]
    return F


def facts(which, kind, F=None):
    """One kind of number in one set. which: "one", "two", or "use" for the set the pages go by today."""
    F = F or load()
    return F[F["use"][kind] if which == "use" else which][kind]


def file(kind, pos="", F=None):
    """The data file behind a kind of number in the set the pages go by today ("use"), from the repo's root: data/rookie-y2.json or data/two/rookies.json."""
    F = F or load()
    return F["files"][F["use"][kind]][kind].replace("{pos}", pos.lower())


def tiers(which, kind, pos=None, F=None):
    """The tier lines as the data files carry them, best first."""
    K = facts(which, kind, F)
    a = list(((K.get(pos) or {}).get("tiers") or K["tiers"]).items())
    return [dict(name=n, min=lo, max=a[i - 1][1] if i else 100) for i, (n, lo) in enumerate(a)]


def marks(which, kind, key, F=None):
    K = facts(which, kind, F)
    return {p: K[p][key] for p in POS if key in K[p]}
