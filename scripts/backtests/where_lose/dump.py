import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'proj_dec28')); sys.argv = ['cons.py', 'check']
import cons as C
import pandas as pd
G, F = C.rows(); FN = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW; FE0 = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.CONS; FE1 = FN + C.CONS
print(list(G.columns)); print('FN', FN)
R = pd.concat([C.season(G, S, FN, FE0, FE1) for S in (2022, 2023, 2024, 2025)]).reset_index(drop=True)
R.to_pickle(os.path.expanduser('~/proj_lab/where/R.pkl')); print(R.shape)
