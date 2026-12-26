#!/usr/bin/env python3
"""Start a battle on one map, by a word in its row of the map list, and take pictures of it.

  xvfb-run -a -s '-screen 0 1280x960x24' python3 onemap.py live3d|classic OUT WORD     (such as 40SPAWN)
"""
import re, sys, time
from pathlib import Path
src = (Path(__file__).parent / 'play.py').read_text(); word = sys.argv[3].lower()
exec(compile(src[:src.index("g, d = start('city')")], 'play.py', 'exec'))
g, d = start('onemap')
try:
    check('skirmish opens', s.open_skirmish(d)); time.sleep(3)
    # A new skirmish opens the map list by itself. Going back from there would leave the skirmish.
    if d.status().stage == 'Skirmish': d.click_id('BUTTON_SELECTMAP', d.status())
    d.wait_for('MapSelector', 60); time.sleep(1)
    count = int(re.search(r'items=(\d+)', d.h.send('control LISTBOX_MAPS get')).group(1))
    ids = [d.h.send(f'control LISTBOX_MAPS item {i} item 0 get') for i in range(count)]
    (out / 'maps.txt').write_text('\n'.join(ids))
    row = next((i for i, m in enumerate(ids) if word in m.lower()), None)
    print('maps', len(ids), 'row', row, flush=True)
    picked = row is not None and s.pick_map(d, row)
    check(f'{word} picked', picked)
    if not picked: raise SystemExit(1)
    s.win_battle = lambda d, **k: p.BattleResult(outcome=p.BattleOutcome.LOST, started_with=0, survivors=0)
    try: print(s.fight_skirmish(d, {'popper': 3, 'skeletoid': 3}))
    except Exception as e: print('fight', type(e).__name__, e)
    end = time.time() + 240
    while d.status().stage != 'BattleView' and time.time() < end:
        st = d.status()
        if st.stage == 'BattleBriefing': d.click_id('BUTTON_REAL_TIME', st)
        elif st.stage == 'BattlePreStart': d.click_id('BUTTON_OK', st)
        elif st.stage == 'MessageBox': shot(d, 'message'); print('message box', d.h.send('controls')[:300], flush=True); d.h.key('Return')
        time.sleep(2)
    check('battle starts', d.status().stage == 'BattleView', d.status().stage)
    view(d, 'battle'); d.h.key('t'); time.sleep(3)
    for i in range(3): d.h.send('scroll 640 300 -1'); time.sleep(1)
    time.sleep(3); shot(d, 'far')
    for i, (key, secs) in enumerate((('up', 3), ('right', 4), ('down', 5), ('left', 8), ('up', 5))):
        d.h.send('keydown ' + key); time.sleep(secs); d.h.send('keyup ' + key); time.sleep(3); shot(d, f'pan-{i}')
    check('game keeps running', g.proc.poll() is None)
finally: print(g.stop())
print('RESULT', 'FAILED: ' + '; '.join(failed) if failed else 'ALL PASSED'); sys.exit(bool(failed))
