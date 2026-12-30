/* J74: one team's lineups. pos 0-3 = QB RB WR TE; slots: qb rb wr te flex(RB WR TE) superflex(any). Men are taken in the order given (best first).
   expected: sum of e over the starters + d x the bench. season: each week the best by ppg among those who played start, an empty spot scores the replacement's ppg. */
static int put(int p, int *o) { if (o[p] > 0) { o[p]--; return p; } if (p && o[4] > 0) { o[4]--; return 4; } if (o[5] > 0) { o[5]--; return 5; } return -1; }
double expected(int n, const int *pos, const double *e, const int *slots, double d) { int o[6]; double s = 0, b = 0; for (int i = 0; i < 6; i++) o[i] = slots[i]; for (int i = 0; i < n; i++) { if (put(pos[i], o) >= 0) s += e[i]; else b += e[i]; } return s + d * b; }
double season(int n, const int *pos, const double *ppg, const double *pts, const unsigned char *played, int weeks, const int *slots, const double *rep) {
  double flex = rep[1] > rep[2] ? rep[1] : rep[2], sup, tot = 0; if (rep[3] > flex) flex = rep[3]; sup = rep[0] > flex ? rep[0] : flex; double r[6] = {rep[0], rep[1], rep[2], rep[3], flex, sup};
  for (int w = 0; w < weeks; w++) { int o[6]; for (int i = 0; i < 6; i++) o[i] = slots[i];
    for (int i = 0; i < n; i++) { if (!played[i * weeks + w]) continue; int p = pos[i], s = -1; if (o[p] > 0 && ppg[i] > r[p]) s = p; else if (p && o[4] > 0 && ppg[i] > r[4]) s = 4; else if (o[5] > 0 && ppg[i] > r[5]) s = 5; if (s >= 0) { o[s]--; tot += pts[i * weeks + w]; } }
    for (int i = 0; i < 6; i++) tot += o[i] * r[i]; }
  return tot; }
/* many trades between one team and its partners at once: what each does to both teams' expected lineups. e: men x 2 (this season, later), val: the page's value (who is cut, who is added).
   tr: 7 ints a trade: partner, up to 3 sent (-1 = none), up to 3 got. out: 4 numbers a trade: me now, me later, them now, them later (after less before) */
static int cmp_n; static double lineup(const int *t, int n, const int *pos, const double *e, int h, const int *slots, double d) { int q[40]; for (int i = 0; i < n; i++) { int m = t[i], j = i; double v = e[2 * m + h]; while (j > 0 && e[2 * q[j - 1] + h] < v) { q[j] = q[j - 1]; j--; } q[j] = m; }
  int o[6]; double s = 0, b = 0; for (int i = 0; i < 6; i++) o[i] = slots[i]; for (int i = 0; i < n; i++) { double v = e[2 * q[i] + h]; if (put(pos[q[i]], o) >= 0) s += v; else b += v; } return s + d * b; }
static int swap_men(const int *team, int size, const int *out, const int *in, const double *val, const int *freem, int nf, int *r) { int n = 0, nin = 0; for (int i = 0; i < size; i++) { int gone = 0; for (int k = 0; k < 3; k++) if (out[k] == team[i]) gone = 1; if (!gone) r[n++] = team[i]; }
  for (int k = 0; k < 3; k++) if (in[k] >= 0) { r[n++] = in[k]; nin++; }
  while (n > size) { int w = 0; for (int i = 1; i < n; i++) if (val[r[i]] < val[r[w]]) w = i; for (int i = w; i < n - 1; i++) r[i] = r[i + 1]; n--; } for (int f = 0; n < size && f < nf; f++) r[n++] = freem[f]; return n; }
void trades(int nt, const int *tr, int me, const int *teams, int size, const int *pos, const double *e, const double *val, const int *freem, int nf, const int *slots, double d, double *out) {
  double base[64][2]; for (int t = 0; t < 64; t++) base[t][0] = -1; int r[40]; (void)cmp_n;
  for (int x = 0; x < nt; x++) { const int *q = tr + 7 * x; int who[2] = {me, q[0]}; for (int s = 0; s < 2; s++) { int t = who[s]; if (base[t][0] < 0) for (int h = 0; h < 2; h++) base[t][h] = lineup(teams + t * size, size, pos, e, h, slots, d);
      int n = swap_men(teams + t * size, size, s ? q + 4 : q + 1, s ? q + 1 : q + 4, val, freem, nf, r); for (int h = 0; h < 2; h++) out[4 * x + 2 * s + h] = lineup(r, n, pos, e, h, slots, d) - base[t][h]; } } }
