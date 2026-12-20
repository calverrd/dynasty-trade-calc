"""Minimal reader for R's serialized .rds (XDR, version 2/3): enough for a data.frame of atomic vectors and list columns."""
import gzip, struct, sys
class R:
    def __init__(s, b): s.b, s.i, s.refs = b, 0, []
    def int(s): v = struct.unpack(">i", s.b[s.i:s.i + 4])[0]; s.i += 4; return v
    def dbl(s, n): v = struct.unpack(f">{n}d", s.b[s.i:s.i + 8 * n]); s.i += 8 * n; return list(v)
    def ints(s, n): v = struct.unpack(f">{n}i", s.b[s.i:s.i + 4 * n]); s.i += 4 * n; return list(v)
    def head(s):
        assert s.b[:2] == b"X\n"; s.i = 2; ver = s.int(); s.int(); s.int()
        if ver == 3: n = s.int(); s.i += n
    def item(s):
        f = s.int(); t = f & 0xFF; has_attr = f & 512; has_tag = f & 1024
        if t == 254: return None            # NILVALUE
        if t == 242: return None            # EMPTYENV
        if t == 253: return ("GLOBALENV",)
        if t == 255: return s.refs[(f >> 8) - 1]
        if t == 251: return None             # MISSINGARG
        if t == 1:                           # SYMSXP
            v = s.item(); s.refs.append(v); return v
        if t == 9:                           # CHARSXP
            n = s.int()
            if n == -1: return None
            v = s.b[s.i:s.i + n].decode("utf8", "replace"); s.i += n; return v
        if t in (2, 3, 4, 5, 6):             # LIST / CLO / ENV / PROM / LANG (pairlists)
            if t == 4:
                s.int(); env = {}; s.refs.append(env); s.item(); s.item(); s.item(); s.item(); return env
            attr = s.item() if has_attr else None
            tag = s.item() if has_tag else None
            car = s.item(); cdr = s.item()
            out = [(tag, car)] + (cdr if isinstance(cdr, list) else [])
            return out
        if t in (10, 13):                    # LGLSXP, INTSXP
            n = s.int(); v = s.ints(n)
            v = [None if x == -2147483648 else x for x in v]
            res = v
        elif t == 14: n = s.int(); res = s.dbl(n)
        elif t == 16: n = s.int(); res = [s.item() for _ in range(n)]
        elif t in (19, 20): n = s.int(); res = [s.item() for _ in range(n)]
        elif t == 238:                       # ALTREP: (class info, state, attr)
            info = s.item(); state = s.item(); attr = s.item()
            cls = info[0][1] if isinstance(info, list) else None
            if cls in ("compact_intseq",): n, st, inc = state; res = [int(st + k * inc) for k in range(int(n))]
            elif cls == "compact_realseq": n, st, inc = state; res = [st + k * inc for k in range(int(n))]
            elif cls in ("deferred_string",): res = [str(x) for x in (state[0][1] if isinstance(state, list) else state)]
            elif cls in ("wrap_real", "wrap_integer", "wrap_string", "wrap_logical"): res = state[0][1] if isinstance(state, list) else state
            else: raise ValueError(f"ALTREP {cls}")
            return res
        else: raise ValueError(f"type {t} at {s.i}")
        if has_attr:
            a = s.item(); return Attr(res, dict((k, v) for k, v in a) if isinstance(a, list) else {})
        return res
class Attr(list):
    def __init__(s, v, a): super().__init__(v); s.attr = a
def read(path):
    r = R(gzip.open(path).read()); r.head(); return r.item()
if __name__ == "__main__":
    x = read(sys.argv[1]); print(type(x), len(x), list(x.attr.keys()) if hasattr(x, "attr") else "")
    print(x.attr.get("names")[:60])
