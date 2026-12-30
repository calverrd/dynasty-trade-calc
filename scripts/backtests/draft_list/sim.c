/* J65: one team drafts off a list, the others take the market's next man. stdin: P T R N a s, then P lines (market score, list score, worth), in market order.
   Each draft: every player gets an arrival, log T = log(place + a) + s x a logistic draw (N214's race), and the other teams take whoever arrives first of those left. Our team, from each seat in
   turn, takes the top score left. The market team takes the market's order. Prints the mean worth of the market haul and of the list's. */
#include <stdio.h>
#include <math.h>
#define MP 100
static unsigned long long S = 0x139408dcbbf7a44ULL;
static double U(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return ((S >> 11) + 0.5) / 9007199254740992.0; }
int main(void) {
  int P, T, R, N; double a, s, v[2][MP], y[MP], mu[MP], sum[2] = {0, 0};
  if (scanf("%d %d %d %d %lf %lf", &P, &T, &R, &N, &a, &s) != 6 || P > MP) return 1;
  for (int i = 0; i < P; i++) { if (scanf("%lf %lf %lf", &v[0][i], &v[1][i], &y[i]) != 3) return 1; mu[i] = log(i + 1 + a); }
  for (int n = 0; n < N; n++) {
    double t[MP]; int o[MP];
    for (int i = 0; i < P; i++) { double u = U(); t[i] = mu[i] + s * log(u / (1 - u)); o[i] = i; }
    for (int i = 1; i < P; i++) { int x = o[i], j = i - 1; while (j >= 0 && t[o[j]] > t[x]) { o[j + 1] = o[j]; j--; } o[j + 1] = x; }
    for (int seat = 0; seat < T; seat++) for (int k = 0; k < 2; k++) {
      char g[MP] = {0}; int q = 0;
      for (int p = 0; p < T * R && p < P; p++) {
        if (p % T != seat) { while (q < P && g[o[q]]) q++; if (q < P) g[o[q]] = 1; continue; }
        int b = -1; for (int i = 0; i < P; i++) if (!g[i] && (b < 0 || v[k][i] > v[k][b])) b = i;
        g[b] = 1; sum[k] += y[b];
      }
    }
  }
  printf("%.6f %.6f\n", sum[0] / N / T, sum[1] / N / T); return 0;
}
