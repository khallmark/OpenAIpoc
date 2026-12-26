#!/usr/bin/env python3
"""Fight one skirmish to its end and take pictures on the way. The other steps only open a battle.

  xvfb-run -a -s '-screen 0 1280x960x24' python3 fight.py live3d|classic OUT [MAP_ROW] [SECONDS]
Fails when the battle can't start, isn't decided in time, the game stops, or its log has errors.
"""
import re, sys, threading, time
from pathlib import Path
src = (Path(__file__).parent / 'play.py').read_text()
row = int(sys.argv[3]) if len(sys.argv) > 3 else 0; budget = float(sys.argv[4]) if len(sys.argv) > 4 else 600
exec(compile(src[:src.index("g, d = start('city')")], 'play.py', 'exec'))
g, d = start('fight'); done = threading.Event()
def pictures():
    # win_battle keeps the main connection busy, so this uses its own.
    n = 0
    while not done.wait(20):
        try:
            h = p.Harness(port=d.h.port)
            h.send(f'screenshot {out}/fight-{n:02}.png'); n += 1
            print('   view:', h.send('gs view3d')[:160] if mode == 'live3d' else '', flush=True)
        except Exception as e: print('   picture failed', type(e).__name__, str(e)[:80], flush=True)
try:
    check('skirmish opens', s.open_skirmish(d)); time.sleep(3)
    check('map picked', s.pick_map(d, row), d.status().stage)
    threading.Thread(target=pictures, daemon=True).start()
    r = s.fight_skirmish(d, {'anthropod': 4, 'popper': 2, 'hyperworm': 2}, budget_s=budget); print(r)
    done.set(); check('battle was fought', r.result_kind == 'gameplay', r.reason)
    if not r.decided: print('undecided:', d.h.send('gs battle')[:400])
    check('battle was decided', r.decided, f'{r.outcome}, {r.survivors} of {r.started_with} left, {r.seconds:.0f} s')
    shot(d, 'fight-end'); print('stage', d.status().stage)
    check('game keeps running', g.proc.poll() is None)
finally: done.set(); print(g.stop())
bad = [l for l in (out / 'fight.log').read_text(errors='replace').splitlines() if 'MusicTrack' not in l and re.search(r'^(E|F|ERR|FATAL)\b|\[(error|fatal)\]|LogError', l, re.I)]
check('no errors in the log', not bad, f'{len(bad)} lines'); print('\n'.join(l[:200] for l in bad[:10]))
print('RESULT', 'FAILED: ' + '; '.join(failed) if failed else 'ALL PASSED'); sys.exit(bool(failed))
