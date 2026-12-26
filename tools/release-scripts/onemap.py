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
    check('skirmish opens', s.open_skirmish(d)); d.click_id('BUTTON_SELECTMAP', d.status()); time.sleep(2)
    rows = d.h.send('controls LISTBOX_MAPS'); (out / 'maps.txt').write_text(rows)
    found = [int(m[1]) for m in re.finditer(r'item[ =:]?(\d+)[^\n]*', rows) if word in m[0].lower()]
    print('rows', found[:5], len(rows), flush=True)
    picked = False
    if found: picked = d.h.send(f'control LISTBOX_MAPS item {found[0]} item 1 click').startswith('OK'); time.sleep(1)
    else:  # Read the label of each choice instead.
        d.h.key('Escape'); time.sleep(1)
        for row in range(1, 60):
            if not s.pick_map(d, row): continue
            if word in d.h.send('controls').lower(): picked = True; print('row', row); break
    check(f'{word} picked', picked)
    s.win_battle = lambda d, **k: p.BattleResult(outcome=p.BattleOutcome.LOST, started_with=0, survivors=0)
    try: print(s.fight_skirmish(d, {'popper': 3, 'skeletoid': 3}))
    except Exception as e: print('fight', type(e).__name__, e)
    end = time.time() + 240
    while d.status().stage != 'BattleView' and time.time() < end:
        st = d.status()
        if st.stage == 'BattleBriefing': d.click_id('BUTTON_REAL_TIME', st)
        elif st.stage == 'BattlePreStart': d.click_id('BUTTON_OK', st)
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
