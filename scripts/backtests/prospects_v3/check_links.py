"""Are the college links right? Every linked player whose ESPN team isn't his draft-file school. Classes 2005-2026, all four positions; reads the inputs files only, no result.

    python3 check_links.py

A wrong link would show up as a school that isn't his. Each name printed here was looked at on Dec 22 2026: all of them changed schools.
"""
import os, re
from collections import Counter, defaultdict
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
SAME = {"Ala-Birmingham": "UAB", "Miami (FL)": "Miami", "Central Florida": "UCF", "Florida International": "Florida Intl", "Mississippi": "Ole Miss", "North Carolina St.": "NC State", "Middle Tenn. St.": "Middle Tennessee", "La-Monroe": "Louisiana Monroe", "Texas-El Paso": "UTEP", "Texas-San Antonio": "UTSA"}      # the draft file's name: ESPN's
D = pd.concat([pd.read_csv(os.path.join(HERE, f"{p}_inputs.csv")).assign(position=p.upper()) for p in ("wr", "rb", "te", "qb")]); D = D[D.yr.between(2005, 2026) & D.last_college.notna() & D.college.notna()]
school, norm = lambda r: re.split(r"[;,/]", str(r.college))[-1].strip(), lambda s: re.sub(r"[^a-z ]", "", s.lower().replace("st.", "state")).strip(); usual = defaultdict(Counter)
for r in D.itertuples(): usual[school(r)][r.last_college] += 1
odd = [r for r in D.itertuples() if r.last_college != usual[school(r)].most_common(1)[0][0] or not norm(r.last_college).startswith(norm(SAME.get(school(r), school(r))))]      # not the team his school is usually linked to, or a team with another name
print(f"{len(D)} linked players, {len(usual)} schools; {len(odd)} linked to another school's team:")
for r in sorted(odd, key=lambda r: r.yr): print(f"  {r.position} {r.yr} pick {int(r.pick)} {r.name}: drafted from {r.college}, linked to {r.last_college}")
