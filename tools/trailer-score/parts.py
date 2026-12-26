"""Shared channel set-up, drum patterns and themes."""
from engine import *


def channels(mx, bpm=144):
	"""Channel strip for every instrument. Gains in dB."""
	q = 60 / bpm
	T = mx.track
	T("kick", "drums", -8.0, room=.04, eq=[(300, -3, 1)])
	T("snare", "drums", -6.0, room=.22, hall=.05, hpass=90)
	T("ghost", "drums", -10, room=.25, hpass=160)
	T("hat", "drums", -6.0, room=.08, hpass=5000)
	T("crash", "drums", -6.5, hall=.12, hpass=1200)
	T("taiko", "drums", -8.5, room=.25, hall=.20, hpass=38)
	T("metal", "drums", -7.0, room=.2, hall=.18, delay=(q * .75, .4, .25), hpass=250)
	T("sub", "bass", -9.0, hpass=28)
	T("bass", "bass", -5.0, duck=.55, eq=[(260, -2.5, 1)])
	T("moog", "bass", -1.0, duck=.4, room=.05)
	T("acid", "bass", -2.0, duck=.3, hall=.05, delay=(q * .75, .4, .22), hpass=130)
	T("braam", "music", -0.5, hall=.22, duck=.25, eq=[(220, -2, 1)])
	T("brass", "music", -1.5, hall=.24, room=.1, duck=.15, eq=[(300, -2.5, .9), (2600, 1.5, 1)], hpass=100)
	T("strings", "music", -3.0, hall=.30, duck=.2, hpass=170, eq=[(350, -2, 1)])
	T("spic", "music", -2.5, room=.3, hall=.14, duck=.15, hpass=150)
	T("choir", "music", -11.5, hall=.40, duck=.15, hpass=150, eq=[(420, -2, 1), (800, -3, 1), (3000, 3, .7)])
	T("arp", "music", -6.0, hall=.16, duck=.3, delay=(q * .75, .45, .4), hpass=200)
	T("arp2", "music", -6, hall=.2, duck=.3, delay=(q * .5, .4, .35), hpass=350)
	T("bell", "music", -12, vast=.35, hall=.1, delay=(q * 1.5, .5, .3), hpass=250)
	T("piano", "music", -4, vast=.28, room=.1, hpass=60)
	T("lead", "music", -5, hall=.3, delay=(q * .75, .42, .3), hpass=250)
	T("glass", "music", -12.0, vast=.5, hpass=900)
	T("pad", "music", -8, hall=.3, duck=.3, hpass=120)
	T("drone", "music", -12, vast=.25, hpass=30)
	T("boom", "effects", -6.0, hall=.15, hpass=26)
	T("riser", "effects", -12, hall=.12, hpass=150)
	T("rev", "effects", -11, hall=.1, hpass=200)
	T("wind", "effects", -20, vast=.3)
	T("fx", "effects", -14, vast=.35, hall=.1)


# Theme "Dome": 1-5-b6, then the raised fourth that refuses to settle.
# Beats are slow beats (72 BPM), four bars per phrase, given in D minor.
DOME1 = [(0, 2, "D4"), (2, 1.5, "A4"), (3.5, .5, "Bb4"), (4, 3, "G#4"), (7, 1, "F4"),
         (8, 1.5, "G4"), (9.5, .5, "Bb4"), (10, 2, "D5"), (12, 3, "C#5"), (15, 1, "A4")]
DOME2 = [(16, 2, "D4"), (18, 1.5, "A4"), (19.5, .5, "Bb4"), (20, 3, "C5"), (23, 1, "A4"),
         (24, 1.5, "Bb4"), (25.5, .5, "G4"), (26, 2, "Eb5"), (28, 4, "E5")]
# Chord per slow bar: bass, voicing
DOME_CH = [("D2", "D3 A3 D4 F4"), ("Bb1", "Bb2 F3 D4 G#4"), ("G1", "G2 D3 Bb3 D4"), ("A1", "A2 E3 A3 C#4"),
           ("D2", "D3 A3 D4 F4"), ("F1", "F2 C3 A3 C4"), ("Eb1", "Eb3 Bb3 Eb4 G4"), ("A1", "A2 E3 G3 C#4")]


def notes(s):
	return [m(k) for k in s.split()]


# 16-step bars. K/S full hits, g ghost snare, h hat, o open hat. Own patterns.
BREAKS = [
    dict(K="x.....x...x.....", S="....x.......x...", g=".......x.x.....x", h="x.x.x.x.x.x.x.x."),
    dict(K="x.....x...xx....", S="....x..x....x...", g=".x.......x....x.", h="x.x.x.x.x.x.x.xx"),
    dict(K="x..x......x.....", S="....x.....x.x...", g=".......x.......x", h="x.xxx.x.x.x.x.x."),
    dict(K="x.....x..x......", S="....x.......x.x.", g=".......x.x......", h="x.x.x.x.x.xxx.o."),
]
FILLS = [
    dict(K="x.....x.........", S="....x..x..x.xxxx", g=".x.......x.x....", h="x.x.x.x........."),
    dict(K="x..x..x..x..x...", S="..x..x..x..x..xx", g="................", h="x...x...x...x..."),
]


def breakbeat(mx, at, bar, pat, energy=1.0, hats=1.0, swing=.012, ghosts=1.0, seed=0, kick_kw=None, ducks=True):
	"""at(bar, beat) -> seconds."""
	r = rng("bb", bar, seed)
	kw = kick_kw or {}
	for s in range(16):
		t = at(bar, s / 4) + (swing if s % 2 else 0) + r.uniform(-.0015, .0015)
		if pat["K"][s] == "x":
			mx.add("kick", t, kick(**kw), energy * (1 if s % 4 == 0 else .88))
			if ducks:
				mx.duck(t, 1)
		if pat["S"][s] == "x":
			v = 1.0 if s in (4, 12) else .72
			mx.add("snare", t, snare(1.0, var=int(r.integers(3))), energy * v)
		if pat["g"][s] == "x" and ghosts:
			mx.add("ghost", t, snare(.45, 215, .06, .5, var=3 + int(r.integers(3))), energy * ghosts * r.uniform(.5, .9))
		if pat["h"][s] != "." and hats:
			o = pat["h"][s] == "o"
			a = (1 if s % 4 == 2 else .62) * r.uniform(.85, 1.1)
			mx.add("hat", t, hat(1.0, .16 if o else .032, var=int(r.integers(4))), hats * a, .1)


def theme(mx, track, at, mel, voice, shift=0, vel=1.0, stretch=1.0, legato=.97, first=0, last=99, g=1.0, **kw):
	"""Play a melody given in slow beats. at(slow beat) -> seconds."""
	for b, d, k in mel:
		if first <= b < last:
			t0, t1 = at(b), at(b + d)
			mx.add(track, t0, voice(m(k) + shift, round((t1 - t0) * legato, 3), vel, **kw), g)
