# The two beta tabs, checked by a second build (Dec 22 2026)

Gemini was out of usage, so the owner asked Claude to do its confirmation pass. Claude built both tabs, so reading the code again would have proved little. These scripts work both tabs out a second time, from the raw files and the
words on the pages, and import nothing from the code that made them.

    python3 rookies.py RAW_DIR        # Rookies 2.0 Beta: 73 checks (rookies.txt)
    python3 prospects.py RAW_DIR      # Prospects 2.0 Beta and the player card's "Before the draft" label: 49 checks (prospects.txt)
    python3 rookies_y24_asbuilt.py    # Dec 29: the Years 2-4 odds, rebuilt by Fable 5.2 in separate code from a full description; takes only the draft-day log-odds from the lab. Every mark, classes 2011-2022: 0.0000 points off (rookies_y24.txt)

RAW_DIR is the folder `rookies_v2/refresh.py` fills. Run `rookies.py` after an update by hand, and when something about the tab changes: it fits the current odds again. The Tuesday run has checks of its own and doesn't need it. It follows this season's class to the
end of the rookie year too: it agreed with the Tuesday run on made-up Weeks 16, 17 and 18 (61 of 61 each). It plays the rest of a season out at random for the career number, where the lab has a formula.

**What held.** All 1,196 rookies: who is on the page, every game in its box, every result and career line. The 2025 and 2026 odds land within a point (typical gap 0.03 to 0.2) and in the same tiers. All 1,277 prospects' odds land within 0.15. Both
tier tables, both AUC tables, the 2005–2010 lines and the 90%+ line count the same. The label is right: the live WR, RB and TE files flag a season in any year of his career, the QB file one in Years 1–3.

**What didn't, all fixed the same day:**
1. **Draft slot was graded too low on the prospects tab.** It went through a refit a class, which cost it up to .022 AUC. The site's own rule since Dec 9 is plain draft order. Against that the retrained models are level (+.002, +.006 and −.008 at the
   mark for WR, RB and TE), so the tab no longer says "slightly better than draft slot alone".
2. **Three quarterbacks' points a game were off by up to half a point** (Dart 19.4 should read 19.3, Purdy 14.7 / 14.6, Tune 1.5 / 1.0), and Lamar Jackson's rookie year read 11.3 in one place and 10.5 in another.
3. **"Hurt" was wrong for six rookies** who were suspended or on an exempt list for some of it. It says "out" now, and the page says what that covers, and what counts as a game: 380 rookies were on the field in games the page doesn't count.
4. **The two tabs printed different draft-day odds** for twelve players, by a point. The rookie tab reads the prospects tab's now.
5. **The source check could pass half a game** (Fable). It uses the live refresh's rule now (N175).

**What this can't do.** It is Claude checking Claude. The definitions are the same on both sides, so a wrong idea would pass. Gemini hasn't seen these fixes.
