# The draft guide's code, kept here until the redraft site moves in

`guide-editions.patch` is the redraft site's branch `guide-editions` (ten commits on its main at f85fefa): the weekly editions, their build step and tests, the engine behind My picks and the one-page sheet, and the guide page itself. This site doesn't use it. It is here as a backup, because the key on the owner's Mac can write to this repository only (Dec 30 2026).

To get it back, in a fresh copy of the redraft site: `git checkout -b guide-editions f85fefa && git am <this folder>/guide-editions.patch`. Tried on Dec 30 after the page went in: the same files, tests 87, 80 and 52 pass.
Make it again after new commits there: `git format-patch --stdout origin/main..guide-editions`. Delete this folder once the branch is on the redraft site's own GitHub, or the pages have moved in here (ONE_SITE_PLAN.md).
