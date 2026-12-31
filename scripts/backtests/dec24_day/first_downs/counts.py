import json, collections
R='/home/claude/raw/sl26/'
for S,W in ((2025,17),(2026,15)):
    d=json.load(open(f'/home/claude/fd/data/stats/{S}.json')); C=d['cols']; n=off=off0=0; bad=[]
    act={w:{r['player_id']:r['stats'] for r in json.load(open(f'{R}stats_{S}_{w}.json')) if r.get('stats')} for w in range(1,W+1)}
    for p in d['players'].values():
        if p['pos'] not in ('QB','RB','WR','TE'): continue
        for row in p['rows']:
            r=dict(zip(C,row))
            if r['w']>W: continue
            a=act[r['w']].get(p.get('sl') or '')
            if a is None: continue
            n+=1; g=lambda k: a.get(k) or 0
            raw=(r['pfd'],r['rfd'],r['cfd']); fx=(r['pfd']-r['ptd'],r['rfd']-r['rtd'],r['cfd']-r['ctd']); sl=(g('pass_fd'),g('rush_fd'),g('rec_fd'))
            off0+=raw!=sl; off+=fx!=sl
            if fx!=sl: bad.append((p['n'],r['w'],fx,sl))
    print(S,'player-games',n,'| first downs differ from Sleeper: as now',off0,'| minus touchdowns',off, bad[:4])
    P=collections.Counter(); A=collections.Counter()
    for w in range(1,W+1):
        for r in json.load(open(f'{R}projections_{S}_{w}.json')):
            st=r['stats']
            if (st.get('pts_ppr') or 0)<5: continue
            a=act[w].get(r['player_id'],{})
            for k in ('pass_fd','rush_fd','rec_fd','rec_40p','rec_yd','rush_yd','pass_yd','bonus_rec_yd_100','bonus_rush_yd_100','bonus_pass_yd_300'): P[k]+=st.get(k) or 0; A[k]+=a.get(k) or 0
    print('   projected / real:', {k:(round(P[k]/A[k],2) if A[k] else None) for k in P})
