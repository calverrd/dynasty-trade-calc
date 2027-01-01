"""python3 clean.py -> clean.txt. Is the price from before Week 1? Season drafts split by the site's own cuts (each file is the drafts begun after its date), read at men whose news has a known date. No result is read. Dates by hand, from the news of the day (not re-looked up here)"""
import os, sys; sys.argv = sys.argv[:1] + ["check"]; HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "lab.py")).read().split("def look(")[0]; exec(compile(src, "lab.py", "exec"))
NEWS = [(2018, "Marqise Lee", "Aug 25"), (2019, "Lamar Miller", "Aug 24"), (2021, "Travis Etienne", "Aug 23"), (2021, "J.K. Dobbins", "Aug 28"), (2021, "Gus Edwards", "Sep 9, kickoff day"), (2015, "Dez Bryant", "Week 1"), (2016, "Keenan Allen", "Week 1"), (2017, "David Johnson", "Week 1"), (2017, "Allen Robinson", "Week 1"), (2017, "Danny Woodhead", "Week 1"), (2018, "Delanie Walker", "Week 1"), (2021, "Raheem Mostert", "Week 1"), (2023, "Aaron Rodgers", "Week 1"), (2023, "J.K. Dobbins", "Week 1"), (2012, "Fred Jackson", "Week 1"), (2013, "Julius Thomas", "Week 1, broke out"), (2014, "Knowshon Moreno", "Week 1, broke out"), (2024, "Christian McCaffrey", "Week 1, a Monday game"), (2024, "Jordan Love", "Week 1")]; out = []
def part(y, a, b): (n, d), (s, e) = read(y, "N", a), read(y, "N", b); e = e.reindex(d.index).fillna(0); m = d.draftsSelectedIn - e.draftsSelectedIn; return n - s, m / max(n - s, 1), (d.averagePick * d.draftsSelectedIn - e.averagePick * e.draftsSelectedIn) / m.where(m > 0)
def show(s): print(s); out.append(s)
show("share of drafts that took him, average pick, (drafts): before START (the price used) | START to MID | and, 2018-2022, before Aug 15 | Aug 15 to START")
for y, nm, day in NEWS:
    x = []
    for a, b in (("ALL", "START"), ("START", "MID"), ("ALL", "AUG15"), ("AUG15", "START"))[:4 if 2018 <= y <= 2022 else 2]:      # the Aug 15 file leaves out late drafts in 2015-2017 and 2023 (men taken in over 100%), and isn't cut at all before 2015
        n, s, p = part(y, a, b); i = WHO.index[WHO.name == nm].intersection(s.index); x.append(f"{s[i[0]]:.0%} at {p[i[0]]:.0f} ({n})" if len(i) and n > 0 else "-")
    show(f"  {y} {nm}, {day}: " + " | ".join(x))
show("\nseason: drafts before START, begun after START; places moved among the first 150 if the late ones are left in (median, most)")
for y in range(2012, 2026): (n, a), (s, _) = read(y, "N", "ALL"), read(y, "N", "START"); _, d = clean((n, a), read(y, "N", "START"), y); r = a.averagePick.reindex(d.index).rank(), d.avg.rank(); g = (r[0] - r[1]).abs()[r[1] <= 150]; k = a[~a.index.isin(d.index)].join(WHO, how="inner"); k = k[~(k.draft_year >= y) & k.position.isin(POS)]; show(f"  {y}: {n - s}, {s}; {g.median():.0f}, {g.max():.0f}; on the raw list only through late drafts: {len(k)} ({', '.join(k.sort_values('averagePick').name.head(4))})")
open(os.path.join(HERE, "clean.txt"), "w").write("\n".join(out) + "\n")
