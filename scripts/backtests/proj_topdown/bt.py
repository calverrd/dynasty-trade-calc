import numpy as np, pandas as pd, time, pickle
def run(df, train, F, POS, games, out):
    keep = [c for c in train.columns if train[c].dtype != object or c in ('player_id', 'position', 'team', 'opp', 'player_display_name')]
    train[keep].to_pickle('train.pkl'); games.to_pickle('games.pkl')
    if out is not None: out.to_pickle('out.pkl')
    pickle.dump(F, open('F.pkl', 'wb'))
    print('saved', train.shape, 'seasons', sorted(train.season.unique()), 'features', len(F))
