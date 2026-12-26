"""drive.py <port> [seconds]: fight the battle already on screen in a held game."""
import sys,time; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from oa_play import *
d=Driver(Harness(port=int(sys.argv[1])),Path(__file__).resolve().parents[2]/'data/forms',shots=Path('/tmp'),verbose=True); d.checks={}
try: print(win_battle(d,budget_s=float(sys.argv[2]) if len(sys.argv)>2 else 400))
except BaseException as e: print(repr(e))
