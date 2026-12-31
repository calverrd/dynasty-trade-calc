/* J93's simulator: the redraft tab's draft_sim.c with one thing added, a rule for OUR team's pick (PLAN.md). Built and run by lab.py.
 * Everything else (the other teams, their noise, the random numbers, lineups, waiver fill-ins) is the original's; rule 0 gives its numbers to the last digit (lab.py --selftest).
 *
 * usage: look file teams QB RB WR TE flex superflex rounds draws noise prior_games first_week last_week [trace]
 * file:  players  waiver points per game (QB RB WR TE);  per player: position adp expected_points_per_game  points in weeks 1-17 (-999 = didn't play)  place (his price moved by the call)  worth  tier
 * rules: 0 next in the order | 1 tiers | 2 what waiting costs | 3 a coin (any position's next man within a round of the top of the order)
 * out:   per rule: rule, points a week over the other teams' average, all-play wins, first, top half, QB RB WR TE drafted, share of our picks that rule 0 wouldn't have made on the same board
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXP 1000
#define MAXT 16
#define DNP -900.0

#define RULES 4
#define EXTRA 30          /* availability.js RACE: names behind the list */
#define RA 10.06
#define RS 0.0914
static int np, no = RULES, pos[MAXP], tier[MAXP], T, Q[4], FLEX, SF, ROUNDS, W0, W1;
static double adp[MAXP], prior[MAXP], pts[MAXP][18], place[MAXP], worth[MAXP], waiver[4], ex[18][MAXP], qi[MAXP + EXTRA], U0[512];

static unsigned long long rs;
static double uniform(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * (1.0 / 9007199254740992.0); }
static double normal(void) { double a = uniform(), b = uniform(); if (a < 1e-300) a = 1e-300; return sqrt(-2 * log(a)) * cos(6.283185307179586 * b); }

/* may this team take position p now? Usual drafting sense: one QB and one TE through round 9 and two at most (three QBs,
 * any time, in superflex), at most 7 RBs and 8 WRs, and every starting spot filled by the last round. */
static int allowed(const int *c, int p, int round) {
    int left = ROUNDS - round + 1, need = 0;
    if (p == 0 && (c[0] >= (SF ? 3 : 2) || (!SF && c[0] >= 1 && round <= 9))) return 0;
    if (p == 3 && (c[3] >= 2 || (c[3] >= 1 && round <= 9))) return 0;
    if ((p == 1 && c[1] >= 7) || (p == 2 && c[2] >= 8)) return 0;
    for (int k = 0; k < 4; k++) { int x = Q[k] - c[k] - (k == p); if (x > 0) need += x; }
    return need <= left - 1;
}

/* a team's points in week w: starters picked by what was expected before the week */
static double lineup(const int *team, int n, int w) {
    double e[4][32], a[4][32], s = 0; int m[4] = {0, 0, 0, 0}, u[4] = {0, 0, 0, 0};
    for (int i = 0; i < n; i++) {
        int j = team[i], p = pos[j], k;
        if (pts[j][w] < DNP) continue;
        for (k = m[p]++; k > 0 && e[p][k - 1] < ex[w][j]; k--) { e[p][k] = e[p][k - 1]; a[p][k] = a[p][k - 1]; }
        e[p][k] = ex[w][j]; a[p][k] = pts[j][w];
    }
    for (int p = 0; p < 4; p++) for (int k = 0; k < Q[p]; k++) {
        if (u[p] < m[p] && e[p][u[p]] >= waiver[p]) s += a[p][u[p]++]; else s += waiver[p];
    }
    for (int k = 0; k < FLEX + SF; k++) {
        int best = -1, any = k >= FLEX; double w0 = waiver[1] > waiver[2] ? waiver[1] : waiver[2], be = w0;
        for (int p = any ? 0 : 1; p < 4; p++) if (u[p] < m[p] && e[p][u[p]] > be) { be = e[p][u[p]]; best = p; }
        s += best < 0 ? w0 : a[best][u[best]++];
    }
    return s;
}

/* availability.js race(), the draft board's tested odds: S(t) = 1 / (1 + exp((t - log(adp + a)) / s)). With u = exp(t / s) and q = exp(-log(adp + a) / s) that is 1 / (1 + u q). */
static void race_setup(void) {
    double top = 0; for (int i = 0; i < np; i++) { qi[i] = exp(-log(adp[i] + RA) / RS); if (adp[i] > top) top = adp[i]; }
    for (int j = 0; j < EXTRA; j++) qi[np + j] = exp(-log(top + 1 + j + RA) / RS);
    U0[0] = 0; for (int m = 1; m <= T * ROUNDS; m++) { double lo = -8, hi = 14; for (int k = 0; k < 40; k++) { double t = (lo + hi) / 2, u = exp(t / RS), n = 0; for (int i = 0; i < np + EXTRA; i++) n += u * qi[i] / (1 + u * qi[i]); if (n < m) lo = t; else hi = t; } U0[m] = exp((lo + hi) / 2 / RS); }
}
/* stay[i] = the chance he's still there after m more picks, for everyone not taken */
static void race_at(const int *taken, int made, int m, double *stay) {
    static int on[MAXP + EXTRA]; int n = 0; for (int i = 0; i < np + EXTRA; i++) if (i >= np || !taken[i]) on[n++] = i;
    double u0 = U0[made], want = m < n - .5 ? m : n - .5, lo = made ? log(u0) * RS : -8, hi = 16;
    for (int k = 0; k < 34; k++) { double t = (lo + hi) / 2, u = exp(t / RS), g = 0; for (int j = 0; j < n; j++) g += (u - u0) * qi[on[j]] / (1 + u * qi[on[j]]); if (g < want) lo = t; else hi = t; }
    double u = exp((lo + hi) / 2 / RS); for (int j = 0; j < n; j++) if (on[j] < np) { double s = (1 + u0 * qi[on[j]]) / (1 + u * qi[on[j]]); stay[on[j]] = s < 1 ? s : 1; }
}
static int by[4][MAXP], nby[4];      /* each position's men, best place first */

/* our pick. now: this pick's number (from 1); next: our next one's, or 0 */
static int choose(int rule, const int *taken, const int *c, int r, int now, int next, double coin) {
    int first[4], b = -1, nc = 0, cand[4]; static double stay[MAXP];
    for (int p = 0; p < 4; p++) { first[p] = -1; if (!allowed(c, p, r)) continue; for (int k = 0; k < nby[p]; k++) if (!taken[by[p][k]]) { first[p] = by[p][k]; break; } if (first[p] >= 0 && (b < 0 || place[first[p]] < place[b] || (place[first[p]] == place[b] && first[p] < b))) b = first[p]; }
    if (!rule || b < 0 || !next) return b;
    for (int p = 0; p < 4; p++) if (first[p] >= 0 && place[first[p]] <= place[b] + T) cand[nc++] = first[p];
    if (rule == 3) return cand[(int)(coin * nc) % nc];
    if (nc < 2) return b;
    race_at(taken, now - 1, next - now, stay);
    double best = -1; int pick = b;
    for (int x = 0; x < nc; x++) {
        int i = cand[x], p = pos[i]; double lost;
        if (rule == 1) {      /* his tier: more likely than not to be empty at our next pick? then what the step down to the next tier costs */
            double none = 1; int below = -1;
            for (int k = 0; k < nby[p]; k++) { int j = by[p][k]; if (taken[j]) continue; if (tier[j] == tier[i]) none *= 1 - stay[j]; else if (tier[j] > tier[i] && below < 0) below = j; }
            if (none <= .5 || below < 0) continue;
            lost = worth[i] - worth[below];
        } else {              /* waitCost(): the best one there now, less the best one expected to be left */
            double none = 1, ev = 0; for (int k = 0; k < nby[p]; k++) { int j = by[p][k]; if (taken[j]) continue; ev += none * stay[j] * worth[j]; none *= 1 - stay[j]; if (none < 1e-4) break; }
            lost = worth[i] - ev;
        }
        if (lost > best + 1e-12 || (lost > best - 1e-12 && place[i] < place[pick])) { best = lost; pick = i; }
    }
    return pick;
}

int main(int argc, char **v) {
    if (argc < 15) return 2;
    FILE *f = fopen(v[1], "r"); if (!f) return 2;
    T = atoi(v[2]); for (int k = 0; k < 4; k++) Q[k] = atoi(v[3 + k]);
    FLEX = atoi(v[7]); SF = atoi(v[8]); ROUNDS = atoi(v[9]); int draws = atoi(v[10]); double noise = atof(v[11]), games = atof(v[12]); W0 = atoi(v[13]); W1 = atoi(v[14]);
    int trace = argc > 15; if (fscanf(f, "%d %lf %lf %lf %lf", &np, waiver, waiver + 1, waiver + 2, waiver + 3) != 5 || np > MAXP || T > MAXT || ROUNDS > 16) return 2;
    for (int i = 0; i < np; i++) {
        if (fscanf(f, "%d %lf %lf", &pos[i], &adp[i], &prior[i]) != 3) return 2;
        for (int w = 1; w <= 17; w++) if (fscanf(f, "%lf", &pts[i][w]) != 1) return 2;
        if (fscanf(f, "%lf %lf %d", &place[i], &worth[i], &tier[i]) != 3) return 2;
        int k = nby[pos[i]]++; for (; k > 0 && place[by[pos[i]][k - 1]] > place[i]; k--) by[pos[i]][k] = by[pos[i]][k - 1]; by[pos[i]][k] = i;
    }
    for (int i = 0; i < np; i++) { double s = 0; int n = 0; for (int w = 1; w <= 17; w++) { ex[w][i] = (games * prior[i] + s) / (games + n); if (pts[i][w] > DNP) { s += pts[i][w]; n++; } } }
    race_setup();
    for (int o = 0; o < no; o++) {
        long moved = 0, ours = 0; double margin = 0, won = 0, first = 0, half = 0, cnt[4] = {0, 0, 0, 0}; long runs = 0;
        for (int slot = 0; slot < T; slot++) for (int d = 0; d < draws; d++) {
            static double price[MAXT][MAXP]; static int taken[MAXP]; int team[MAXT][32], n[MAXT] = {0}, c[MAXT][4]; double total[MAXT] = {0}, w1 = 0, others = 0; int rank = 1, weeks = 0;
            rs = 88172645463325252ULL ^ ((unsigned long long)(d + 1) * 2654435761ULL) ^ ((unsigned long long)(slot + 1) * 40503ULL << 20);
            for (int q = 0; q < 8; q++) uniform();
            for (int t = 0; t < T; t++) for (int i = 0; i < np; i++) price[t][i] = adp[i] * exp(noise * normal());
            memset(taken, 0, sizeof taken); memset(c, 0, sizeof c);
            for (int r = 1; r <= ROUNDS; r++) for (int k = 0; k < T; k++) {
                int t = r & 1 ? k : T - 1 - k, b = -1; double bv = -1e18;
                if (t == slot) {
                    int now = (r - 1) * T + k + 1, next = r < ROUNDS ? r * T + T - k : 0; b = choose(o, taken, c[t], r, now, next, uniform());
                    ours++; moved += o && b != choose(0, taken, c[t], r, now, next, 0);
                    if (trace) { printf("P %d %d %d %d %d %d %d %d %d |", o, r, now, next, b, c[t][0], c[t][1], c[t][2], c[t][3]); for (int i = 0; i < np; i++) if (taken[i]) printf(" %d", i); printf("\n"); }
                } else for (int i = 0; i < np; i++) {
                    if (taken[i] || !allowed(c[t], pos[i], r)) continue;
                    double x = -price[t][i];
                    if (x > bv) { bv = x; b = i; }
                }
                if (b >= 0) { taken[b] = 1; team[t][n[t]++] = b; c[t][pos[b]]++; }
            }
            for (int w = W0; w <= W1; w++, weeks++) {
                double x[MAXT];
                for (int t = 0; t < T; t++) { x[t] = lineup(team[t], n[t], w); total[t] += x[t]; }
                for (int t = 0; t < T; t++) if (t != slot) w1 += x[slot] > x[t] ? 1 : x[slot] == x[t] ? .5 : 0;
            }
            for (int t = 0; t < T; t++) if (t != slot) { rank += total[t] > total[slot]; others += total[t]; }
            margin += (total[slot] - others / (T - 1)) / weeks; won += w1 / (weeks * (T - 1)); first += rank == 1; half += rank <= T / 2; runs++;
            for (int p = 0; p < 4; p++) cnt[p] += c[slot][p];
        }
        printf("%d %.5f %.5f %.5f %.5f %.2f %.2f %.2f %.2f %.4f\n", o, margin / runs, won / runs, first / runs, half / runs, cnt[0] / runs, cnt[1] / runs, cnt[2] / runs, cnt[3] / runs, (double)moved / ours);
    }
    return 0;
}
