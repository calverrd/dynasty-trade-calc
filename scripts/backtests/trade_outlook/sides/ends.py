# J102, report only (PLAN8.md, "Side checks"): run from scripts/backtests/trade_outlook, after groups.py, which keeps the rows in TRADE_LAB
import re, os
src = open(os.path.join(os.getcwd(), 'sides', 'groups2.py')).read(); exec(src[:src.index("    for n, t in {")].rsplit("for h in", 1)[0])
for h in ('long', 'now'):
    q = A0[:, 3] == J.HOR.index(h); A, k_ = A0[q], ks[q]; P, _ = C.forecast(A, k_, [C.COL[c] for c in C.READS[h]], main); y = C.won(A[:, 11]); m = np.isin(k_, main); a, b, c, d_ = sp[q], sa[q], gp[q], ga[q]; now, fut = A[:, 7], A[:, 9]
    w = .15 * .6 if h == 'long' else .6; L = now / w
    def show(n, t):
        t = t & m; s = [(100 * P[t & (A[:, 0] == z)].mean(), 100 * y[t & (A[:, 0] == z)].mean()) for z in C.YEARS if (t & (A[:, 0] == z)).sum() >= 8]
        print(f"  {n:58s} n {t.sum():5d}" + (f"  said {100*P[t].mean():.0f} happened {100*y[t].mean():.0f}; by summer {np.mean([b_-a_ for a_, b_ in s]):+.0f}, {sum(b_>a_ for a_, b_ in s)} of {len(s)} up; worth {np.nanmean(A[t,12]):+.0f}%" if t.sum() > 30 else ""))
    print('\n', h, 'lineup change quantiles', np.round(np.percentile(L[m], [1, 5, 25, 50, 75, 95, 99]), 1))
    for lo, hi in ((0, 20), (20, 25), (25, 30), (30, 35), (65, 70), (70, 75), (75, 80), (80, 85), (85, 101)): show(f"chance {lo} to {hi}", (100 * P >= lo) & (100 * P < hi))
    for lo in (27, 28, 29): show(f"sends an RB of {lo}+, gets a man under 25, lineup down 5%+", (a == 'RB') & (b >= lo) & (d_ < 25) & (L < -5)); show(f"sends an RB of {lo}+, lineup down 10%+", (a == 'RB') & (b >= lo) & (L < -10)); show(f"gets an RB of {lo}+, lineup up 10%+", (c == 'RB') & (d_ >= lo) & (L > 10))
    show("sends a man of 28+ (not QB), gets one under 25, lineup down 10%+", (a != 'QB') & (b >= 28) & (d_ < 25) & (L < -10)); show("fut +15 points or more, lineup down 10%+", (fut > 15) & (L < -10))
