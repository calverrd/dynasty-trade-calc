"""The owner's own Sleeper leagues, for the Python jobs that need them. Where they are kept and why: scripts/my_leagues.mjs, which this follows.

ids()  -> their IDs in the link's order (League A, B, C, D), [] when there is no link.   need() -> the same, or stops with a line that says what's missing.
"""
import base64, json, os, re, sys

MISSING = ('MY_LEAGUES is empty: open the site, + League, "Copy a link to my leagues", and save that link as the GitHub Actions secret MY_LEAGUES '
           '(on a computer: in ~/.dtc_my_leagues)')


def _text():
    if "MY_LEAGUES" in os.environ: return os.environ["MY_LEAGUES"].strip()
    try:
        with open(os.path.expanduser("~/.dtc_my_leagues"), encoding="utf-8") as f: return f.read().strip()
    except OSError:
        return ""


def ids(text=None):
    t = _text() if text is None else text; m = re.search(r"[?&]my=([\w-]+)", t) or re.match(r"([\w-]+)$", t)
    if not m: return []
    try:
        b = m.group(1); rows = json.loads(base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)).decode("utf-8"))
        return [str(x[0]) for x in rows if re.fullmatch(r"\d{12,24}", str(x[0]))]
    except (ValueError, TypeError, IndexError):
        return []


def need():
    a = ids()
    if not a: sys.exit(MISSING)
    return a
