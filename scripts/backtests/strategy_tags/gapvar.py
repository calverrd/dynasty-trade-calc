import runpy, io, contextlib  # run from this folder: python3 gapvar.py
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path('cuts.py')
d, show, M = G['d'], G['show'], G['M']
m = M['rsell_gap']
print("rsell_gap variants (12-month value; sells are right when they trail the Hold median):")
show("as shipped: WR / TE 26+, QB 29+", m, 'v12', -1)
show("WR / TE 28+, QB 29+", m & ((d.pos == 'QB') | (d.age >= 28)), 'v12', -1)
show("WR / TE 28+, no QBs", m & (d.pos != 'QB') & (d.age >= 28), 'v12', -1)
show("WR / TE 28+, QB 31+", m & (((d.pos != 'QB') & (d.age >= 28)) | ((d.pos == 'QB') & (d.age >= 31))), 'v12', -1)
show("WR 28+ only", m & (d.pos == 'WR') & (d.age >= 28), 'v12', -1)
show("WR / TE 28+, no QBs (6 months)", m & (d.pos != 'QB') & (d.age >= 28), 'v6', -1)
show("WR / TE 30+, no QBs", m & (d.pos != 'QB') & (d.age >= 30), 'v12', -1)
show("dropped players: WR / TE 26-28", m & (d.pos != 'QB') & (d.age < 28), 'v12', -1)
show("dropped players: QBs", m & (d.pos == 'QB'), 'v12', -1)
# what the dropped players would become: HOLD (the next rule, rsell_gate, needs a contender SELL, which a win-now gap player never is)
print("overlap with the age-cliff flag (already a sell):", int((m & (d.flag != '')).sum()))
