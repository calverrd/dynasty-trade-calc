"""After the run: why the pushes came out at exactly 0. Reports only. The same environment as lab.py; python3 after.py -> out/after.txt"""
import os, sys; sys.argv = ["lab.py"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lab as M
from scipy.optimize import minimize
def free(Q, G, Y):
    q = M.F.lgt(Q); f = lambda b: (lambda z: ((np.logaddexp(0, z) - Y * z).mean(1).sum() + (b ** 2).sum() / (2 * M.TAU ** 2), G.T @ (M.F.sig(z) - Y).mean(1) + b / M.TAU ** 2))(q + (G @ b)[:, None]); return minimize(f, np.zeros(G.shape[1]), jac=True, method="L-BFGS-B").x
if __name__ == "__main__":
    U = M.setup(); M.say("With either direction allowed, the push a standard deviation (log-odds), average of 13 fits, how many of 13 are above 0, and what it does")
    for s in list(M.INS) + list(M.ALSO): M.fit = free; P, b = M.new(U, {s: 1}); M.say(f"  {s}: {b.mean():+.3f}, {int((b > 0).sum())} of 13; " + M.line(M.read(U, P)))
    open(os.path.join(M.HERE, "out", "after.txt"), "w").write("\n".join(M.L) + "\n")
