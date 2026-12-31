#!/usr/bin/env python3
"""The builder's check of the checker's findings 3, 4 and 6 (README.md, "The checker's review"). Written Dec 28 2026 AFTER the scored run and after the
review. It scores no new form: the same three passes, described further, so nothing here can pass or fail anything.

    python3 after_review.py [--work DIR]      # run lab.py first with the same --work: it is the one that fetches the draft list this reads

It runs recheck_passes.py's own count (that file's text, with the lines below added inside its loop) and prints, for each of the three passes:
  - 2005-2010 without the three players who help most (the plan's test 5 looks at 2011-2023 only; this is the same rule on the older classes);
  - the top end of the range as filed (90% over the position's looks) and over all 41 looks of the lab, by redraws of classes and by a t range on the
    13 class averages. Only the filed one is the pass rule; the others are a sensitivity check;
  - the filed top end over 100 other seeds.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "recheck_passes.py")).read().replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}")
hook = '''
    from scipy import stats
    o, oh = out["old"][~new], out["old_head"][~new]; yo = yr[~new]; nm = D.name.values[~new]
    say(f"  2005-2010 ({len(o)} players, {int(yo.max() - yo.min() + 1)} classes): all marks {o.mean():+.4f}, without its best three {np.sort(o)[3:].mean():+.4f}; head mark {oh.mean():+.4f}, without its best three {np.sort(oh)[3:].mean():+.4f}; classes lower {int((pd.Series(o).groupby(yo).sum() < 0).sum())} of 6")
    say("    the three who help most at the head mark: " + ", ".join(nm[np.argsort(oh)[:3]]) + "; over all marks: " + ", ".join(nm[np.argsort(o)[:3]]))
    cm = tot / cnt; se = cm.std(ddof=1) / np.sqrt(13)
    for lab, kk in ((f"as filed (90% over {K[pos]} looks)", K[pos]), ("over all 41 looks", 41)):
        a2 = .10 / kk; say(f"  top end of the range, {lab}: redraws {np.percentile(draws, 100 * (1 - a2 / 2)):+.5f}; t range on the 13 class averages {cm.mean() + stats.t.ppf(1 - a2 / 2, 12) * se:+.5f}")
    tops = []
    for sd in range(100):
        r2 = np.random.RandomState(sd); dr = np.array([(lambda i: tot[i].sum() / cnt[i].sum())(r2.randint(0, 13, 13)) for _ in range(20000)]); tops.append(np.percentile(dr, 100 * (1 - a / 2)))
    say(f"  top end as filed over 100 other seeds: {min(tops):+.5f} to {max(tops):+.5f}; at or above 0 in {sum(t >= 0 for t in tops)}")
'''
key = '    say(f"  tests 1-7 here'; assert src.count(key) == 1; src = src.replace(key, hook + key)
old = 'os.path.join(HERE, "out", "recheck_passes.txt")'; assert src.count(old) == 1; src = src.replace(old, 'os.path.join(HERE, "out", "after_review.txt")')
old = 'say("p2_refine/recheck_passes.py: the three passes counted again'; assert src.count(old) == 1; src = src.replace(old, 'say("p2_refine/after_review.py (written after the scored run and the review; no new form, no verdict). Below: recheck_passes.py\'s count with a few more lines for each form. Full-sample point differences in log loss, new minus the tab\'s model.\\n" + "p2_refine/recheck_passes.py: the three passes counted again')
exec(compile(src, "recheck_passes.py + after_review", "exec"))
