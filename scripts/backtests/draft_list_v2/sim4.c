/* J72: draft_list/sim.c's room (N214's race on the real order), our seat by a fixed value for each man, taking the top one left (ahead = 0) or looking one pick ahead (ahead = 1): the man with the best
   (his value + the expected value of the best man left at our next pick). Chances: a remaining man's arrival is log-logistic round the place WE think he has (mu2); now = the time by which c men should have
   arrived, next = the time by which T - 1 more of those left should have. Returns the mean haul over every seat. In the room's order: mu2, value, worth. */
#include <math.h>
#include <string.h>
#define MP 100
static unsigned long long S;
static double U(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return ((S >> 11) + 0.5) / 9007199254740992.0; }
static double sv(double t, double mu, double s) { return 1 / (1 + exp((t - mu) / s)); }
/* chances to be there at our next pick; g = gone */
void lasts(int P, const char *g, int c, int k, double s, const double *mu2, double *q) {
  double lo = -3, hi = 9; if (c <= 0) lo = hi = -50; for (int it = 0; it < 18 && c > 0; it++) { double t = (lo + hi) / 2, e = 0; for (int i = 0; i < P; i++) e += 1 - sv(t, mu2[i], s); if (e < c) lo = t; else hi = t; }
  double t0 = (lo + hi) / 2, s0[MP]; int left = 0; for (int i = 0; i < P; i++) { s0[i] = sv(t0, mu2[i], s); left += !g[i]; }
  if (left <= k) { for (int i = 0; i < P; i++) q[i] = 0; return; }
  lo = t0 < -3 ? -3 : t0; hi = 12; for (int it = 0; it < 18; it++) { double t = (lo + hi) / 2, e = 0; for (int i = 0; i < P; i++) if (!g[i]) e += 1 - sv(t, mu2[i], s) / s0[i]; if (e < k) lo = t; else hi = t; }
  double t1 = (lo + hi) / 2; for (int i = 0; i < P; i++) q[i] = g[i] ? 0 : sv(t1, mu2[i], s) / s0[i];
}
/* ord = men by value, best first */
int choose(int P, const char *g, int c, int k, int cand, double s, const double *mu2, const double *V, const int *ord) {
  int first = -1, n = 0, best = -1; double q[MP], bv = -1; for (int j = 0; j < P && first < 0; j++) if (!g[ord[j]]) first = ord[j];
  if (first < 0 || k < 0) return first;
  lasts(P, g, c, k, s, mu2, q);
  for (int j = 0; j < P && n < cand; j++) { int i = ord[j]; if (g[i]) continue; n++; double e = V[i], no = 1; for (int m = 0; m < P && no > 1e-4; m++) { int z = ord[m]; if (g[z] || z == i) continue; e += V[z] * q[z] * no; no *= 1 - q[z]; } if (e > bv + 1e-9) { bv = e; best = i; } }
  return best; }
double haul(int P, int T, int R, int N, double a, double s, int ahead, int cand, const double *mu2, const double *V, const double *y) {
  double mu[MP], sum = 0; int L = T * R < P ? T * R : P, ord[MP]; S = 0x139408dcbbf7a44ULL;
  for (int i = 0; i < P; i++) { mu[i] = log(i + 1 + a); ord[i] = i; } for (int i = 1; i < P; i++) { int x = ord[i], j = i - 1; while (j >= 0 && V[ord[j]] < V[x]) { ord[j + 1] = ord[j]; j--; } ord[j + 1] = x; }
  for (int n = 0; n < N; n++) {
    double t[MP]; int o[MP];
    for (int i = 0; i < P; i++) { double u = U(); t[i] = mu[i] + s * log(u / (1 - u)); o[i] = i; }
    for (int i = 1; i < P; i++) { int x = o[i], j = i - 1; while (j >= 0 && t[o[j]] > t[x]) { o[j + 1] = o[j]; j--; } o[j + 1] = x; }
    for (int seat = 0; seat < T; seat++) { char g[MP]; memset(g, 0, MP); int q = 0;
      for (int p = 0; p < L; p++) {
        if (p % T != seat) { while (q < P && g[o[q]]) q++; if (q < P) g[o[q]] = 1; continue; }
        int k = choose(P, g, p, ahead && p + T < L ? T - 1 : -1, cand, s, mu2, V, ord); g[k] = 1; sum += y[k]; } } }
  return sum / N / T; }
