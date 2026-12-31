import sys,json,os,collections; T=sys.argv[1]; sys.path.insert(0,T+'/pristine/scripts/proj'); import fetch_fp_ecr as FE
g=open(os.path.expanduser('~/dec22_raw/games.csv')).read(); P=json.load(open(T+'/ecr/plan.json')); c=collections.defaultdict(list)
for s,w,l,when,sha in P:
    f=f'{T}/ecr/f/{sha}.csv'
    if s==2026 and l!='sat' and os.path.exists(f):
        k=FE.week_from_games(FE.parse(open(f).read()),g); c[l].append((w,k==(2026,w),k,when[5:16]))
for l in c: print(l,sum(x[1] for x in c[l]),'of',len(c[l]),"are this week's by the live code's own test; misses",[x for x in c[l] if not x[1]][:15])
