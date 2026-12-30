/* J71 look 3: draft_list/sim.c's room (N214's race), with our list scored afresh at each of our picks. For one draft of our price: P T R N a s | slide (0/1) sp | then P lines, in the room's order:
   (our log price, the other half's log worth x its weight, worth) | b0 b1 b2 w (the market curve and its weight). slide: a man still there after c picks can't have gone before c + 1, so his log price
   becomes the mean of a normal(our log price, sp) cut off below log(c + 1). Returns the mean haul of our seat, over every seat. */
#include <math.h>
#include <string.h>
#define MP 100
static unsigned long long S;
static double U(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return ((S >> 11) + 0.5) / 9007199254740992.0; }
double haul(int P, int T, int R, int N, double a, double s, int slide, double sp, const double *lp, const double *ow, const double *y, const double *b, double w) {
  static double V[MP * 8][MP]; double mu[MP], sum = 0; S = 0x139408dcbbf7a44ULL; int L = T * R < P ? T * R : P;
  for (int i = 0; i < P; i++) mu[i] = log(i + 1 + a);
  for (int c = 0; c < L; c++) for (int i = 0; i < P; i++) {
    double x = lp[i]; if (slide && c) { double z = (log(c + 1) - x) / sp, q = 0.5 * erfc(z / 1.4142135623730951); x = q > 1e-9 ? x + sp * exp(-0.5 * z * z) / 2.5066282746310002 / q : log(c + 1) + sp / z; }
    double m = b[0] + b[1] * x + b[2] * exp(x); if (m < 0) m = 0; V[c][i] = w * m + ow[i]; }
  for (int n = 0; n < N; n++) {
    double t[MP]; int o[MP];
    for (int i = 0; i < P; i++) { double u = U(); t[i] = mu[i] + s * log(u / (1 - u)); o[i] = i; }
    for (int i = 1; i < P; i++) { int x = o[i], j = i - 1; while (j >= 0 && t[o[j]] > t[x]) { o[j + 1] = o[j]; j--; } o[j + 1] = x; }
    for (int seat = 0; seat < T; seat++) { char g[MP]; memset(g, 0, MP); int q = 0;
      for (int p = 0; p < L; p++) {
        if (p % T != seat) { while (q < P && g[o[q]]) q++; if (q < P) g[o[q]] = 1; continue; }
        int k = -1; for (int i = 0; i < P; i++) if (!g[i] && (k < 0 || V[p][i] > V[p][k])) k = i;
        g[k] = 1; sum += y[k]; } } }
  return sum / N / T; }
