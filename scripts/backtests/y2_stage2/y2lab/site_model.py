"""Run the site's scripts/y2/y2_model.py unchanged on the cached nflverse files (no network) and hand back its globals.
The only patch is the clock: cached files are treated as fresh so nothing is downloaded."""
import os, sys, time, runpy, pickle
def run(raw='/tmp/y2raw2', out='/tmp/y2out/rookie-y2.json', script='/home/claude/rbrepo/scripts/y2/y2_model.py'):
    real = os.path.getmtime
    os.path.getmtime = lambda p: time.time()
    argv = sys.argv; sys.argv = [script, raw, out]
    try:
        g = runpy.run_path(script, run_name='__main__')
    finally:
        os.path.getmtime = real; sys.argv = argv
    return g
if __name__ == '__main__':
    g = run()
    g['F'].to_pickle('/home/claude/y2lab/F_site.pkl')
