"""Three one-minute directions. Usage: sketches.py OUTDIR [a b c]"""
import sys
import time

import soundfile as sf

from parts import *


def sketch_a():
	"""DOME: orchestral synth brass over a broken beat. 72 / 108 / 144 BPM, D minor."""
	tp = Tempo([dict(name="quiet", bars=2, bpm=72), dict(name="reveal", bars=4, bpm=72),
	            dict(name="fly", bars=4, bpm=108, bpm_end=144), dict(name="city", bars=8, bpm=144),
	            dict(name="battle", bars=8, bpm=144), dict(name="end", bars=2, bpm=72)])
	mx = Mix(tp.end)
	channels(mx)
	at = lambda n: (lambda b, x=0.0: tp.at(n, b, x))
	q = at("quiet")
	mx.add("drone", 0, strings(m("D2"), 7, .6, .5, 2.5, 2), 1)
	mx.add("wind", 0, fade(wind(9, 1), 2, 2))
	mx.add("glass", 0, glass(tuple(notes("A5 D6 G#6")), 9.0))
	for b, k in ((1, "D4"), (2.5, "A4"), (4, "Bb4"), (6, "G#4")):
		mx.add("piano", q(0, b), piano(m(k), .5))
	mx.add("rev", q(2) - 2, reverse(crash(1, 3), 2))
	rv = at("reveal")
	mx.add("boom", rv(0), boom(1, 29))
	mx.add("crash", rv(0), crash(1, 4))
	theme(mx, "brass", lambda b: rv(0, b), DOME1, brass)
	theme(mx, "brass", lambda b: rv(0, b), DOME1, brass, -12, .8)
	for i in range(4):
		b, v = DOME_CH[i]
		mx.add("sub", rv(i), reese(m(b), 3.2, .8, .5))
		mx.add("taiko", rv(i), taiko(1, 58, .7))
		mx.add("taiko", rv(i, 2.75), taiko(.7, 70, .4))
		mx.add("taiko", rv(i, 3), taiko(.8, 64, .5))
		for k in notes(v):
			mx.add("choir", rv(i), choir(k, 3.2, .8, "ah"), .6)
			mx.add("strings", rv(i), strings(k, 3.2, .8), .5)
	f = at("fly")
	for i in range(4):
		for s in range(16):
			k = notes(DOME_CH[[4, 5, 6, 7][i]][1])[(0, 2, 1, 3, 0, 2, 3, 1)[s % 8]] + 12 * (s % 3 == 0)
			mx.add("arp", f(i, s / 4), pluck(k, .6 + .4 * (s % 3 == 0), .3 + i * .15))
			mx.add("spic", f(i, s / 4), spic(k - 12, .9 if s % 3 == 0 else .5))
		for k in range(4):
			mx.add("kick", f(i, k), kick()), mx.duck(f(i, k))
		for s in range(4 * 2 ** min(i, 2)):
			mx.add("snare", f(i, s * 4 / (4 * 2 ** min(i, 2))), snare(.7, var=s % 3), .2 + .2 * i)
	mx.add("riser", f(0), riser(f(4) - f(0) - .3, 1.2, tone=50))
	c = at("city")
	riff = [(0, .7, "D1"), (.75, .3, "D1"), (1.5, .4, "F1"), (2, .4, "D1"), (2.75, .3, "D1"), (3.25, .6, "Eb1")]
	riff2 = [(0, .7, "D1"), (.75, .3, "D1"), (1.5, .4, "G#1"), (2, .4, "G1"), (2.75, .3, "F1"), (3.25, .6, "C1")]
	mx.add("boom", c(0), boom(1, 32, 120, 2))
	for i in range(8):
		breakbeat(mx, c, i, FILLS[0] if i == 7 else BREAKS[i % 4])
		for b, d, k in (riff, riff2)[i % 2]:
			mx.add("bass", c(i, b), reese(m(k) + 12, round(d * 60 / 144, 3), 1, 1, i * .2))
		if i % 2 == 0:
			mx.add("braam", c(i), braam(tuple(notes("D2 A2 D3 G#3" if i % 4 else "D2 A2 D3 F3")), 1.1))
			mx.add("crash", c(i), crash(.8, 2.5, i))
	b = at("battle")
	theme(mx, "brass", lambda x: b(0, x * 2), DOME1, brass, 0, 1, bright=1.3)
	theme(mx, "brass", lambda x: b(0, x * 2), DOME1, brass, 12, .7, bright=1.2)
	for i in range(8):
		breakbeat(mx, b, i, FILLS[1] if i == 7 else BREAKS[(i + 1) % 4], 1.05)
		ro, v = DOME_CH[i // 2]
		for s in range(8):
			mx.add("bass", b(i, s / 2), reese(m(ro) + (12 if m(ro) < 30 else 0), .17, 1, 1.1, s / 8))
		for s in range(16):
			k = notes(v)[(0, 2, 1, 3, 2, 1, 3, 2)[s % 8]]
			mx.add("spic", b(i, s / 4), spic(k + 12, .95 if s % 3 == 0 else .55))
		if i % 2 == 0:
			for k in notes(v):
				mx.add("choir", b(i), choir(k + 12, 3.2, 1, "ah"), .6)
	e = at("end")
	mx.add("boom", e(0), boom(1.1, 28, 110, 5))
	mx.add("braam", e(0), braam(tuple(notes("D1 D2 A2 D3")), 2.5))
	mx.add("crash", e(0), crash(1, 5))
	mx.add("bell", e(0, 4), bell(m("G#5"), .7, 3))
	return tp, mx


def sketch_b():
	"""UNDERCITY: acid line, FM bells and a fast break. 152 BPM, E phrygian."""
	tp = Tempo([dict(name="i", bars=8, bpm=152), dict(name="b", bars=8, bpm=152), dict(name="d", bars=16, bpm=152),
	            dict(name="e", bars=6, bpm=152)])
	mx = Mix(tp.end)
	channels(mx, 152)
	at = lambda n: (lambda b, x=0.0: tp.at(n, b, x))
	I, B, D, E = (at(k) for k in "ibde")
	call = [(0, "E5"), (.75, "B5"), (1.5, "F5"), (3, "A5"), (4.5, "E5"), (5.25, "G5"), (6, "F5"), (7.5, "D5")]
	for sec, n in ((I, 8), (B, 8), (D, 16)):
		for i in range(0, n, 2):
			for x, k in call:
				mx.add("bell", sec(i, x), bell(m(k) - (12 if i % 4 == 2 else 0), .7, 2, 2.01 + 1.5 * (i % 4 == 0), 1.8), .9)
	mx.add("wind", 0, fade(wind(14, 2), 2, 2))
	seq = "E2 E2 F3 E2 . E3 E2 G2 E2 . F2 E2 D3 E2 B2 F2".split()
	total = 0
	for sec, n, lo, hi in ((I, 8, .02, .14), (B, 8, .14, .6), (D, 16, .3, .7)):
		for i in range(n):
			prev = None
			cut = lo + (hi - lo) * i / n
			for s, k in enumerate(seq):
				if k != "." and (sec is not I or i >= 2):
					mx.add("acid", sec(i, s / 4), acid(m(k), .09 if s % 3 else .14, 1 if s % 5 == 0 else .55, round(cut, 2), prev if s % 4 == 3 else None))
					prev = m(k)
	for i in range(8):
		for k in range(4):
			if i < 7:
				mx.add("kick", B(i, k), kick(1, 48, .3)), mx.duck(B(i, k))
			mx.add("hat", B(i, k + .5), hat(1, .1), .5 + i * .06)
		if i >= 4:
			for s in range(16):
				mx.add("snare", B(i, s / 4), snare(.6, 220, .07, var=s % 3), .08 + .1 * (i - 4) + .02 * s / 4)
	mx.add("riser", B(4), riser(B(8) - B(4), 1.2, tone=52))
	roots = ["E1", "E1", "F1", "D1"]
	hoover = {0: "E3 B3 E4", 2: "F3 C4 F4", 3: "D3 A3 D4"}
	for i in range(16):
		breakbeat(mx, D, i, FILLS[0] if i % 8 == 7 else BREAKS[(i * 3) % 4], 1.05, 1.2, .008, 1.4, 5, dict(tone=48))
		ro = m(roots[i % 4]) + 12
		for x, d in ((0, 1.2), (1.5, .4), (2.5, 1.3)):
			mx.add("bass", D(i, x), reese(ro, round(d * 60 / 152, 3), .9, .8, i * .13))
		if i % 4 in hoover and i >= 4:
			for x, d in ((0, .4), (.75, .4), (1.5, .9)):
				mx.add("braam", D(i, x), braam(tuple(notes(hoover[i % 4])), round(d * 60 / 152, 3), .9, 7), .6)
		if i % 8 == 0:
			mx.add("crash", D(i), crash(1, 3, i))
	mel = [(0, 3, "B4"), (3, 1, "C5"), (4, 4, "F5"), (8, 3, "E5"), (11, 1, "D5"), (12, 4, "A4")]
	mx.add("lead", D(8), line([(x * 60 / 152 + j * 16 * 60 / 152, d * 60 / 152, m(k) + 12 * j, .9) for j in (0, 1) for x, d, k in mel], bright=1.2))
	mx.add("boom", D(0), boom(1, 34, 120, 2)), mx.add("boom", E(0), boom(1.1, 30, 110, 5))
	mx.add("crash", E(0), crash(1, 5))
	for x, k in call:
		mx.add("bell", E(1, x), bell(m(k), .6, 4))
	return tp, mx


def sketch_c():
	"""ASH CATHEDRAL: choir, tolling metal and giant drums. Slow 6/8, C minor."""
	tp = Tempo([dict(name="i", bars=6, bpm=162, beats=6), dict(name="v", bars=8, bpm=162, beats=6),
	            dict(name="f", bars=10, bpm=162, beats=6), dict(name="e", bars=3, bpm=150, beats=6)])
	mx = Mix(tp.end)
	channels(mx, 108)
	at = lambda n: (lambda b, x=0.0: tp.at(n, b, x))
	I, V, F, E = (at(k) for k in "ivfe")
	bar = 6 * 60 / 162
	mx.add("wind", 0, fade(wind(20, 5, 120, 500), 3, 3), 1.4)
	mx.add("drone", 0, strings(m("C2"), 13, .7, .4, 3, 2))
	for i in (0, 2, 4):
		mx.add("metal", I(i, 0), metal(.6, 196, 3.5, i))
		mx.add("bell", I(i, 0), bell(m("C4"), .7, 5, 1.41, 2.6))
	mx.add("choir", I(2), choir(m("G3"), bar * 2, .5, "oo", 1)), mx.add("choir", I(4), choir(m("Ab3"), bar * 2, .5, "oo", 1))
	ch = [("C2", "C3 G3 C4 Eb4"), ("Ab1", "Ab2 Eb3 C4 F4"), ("Db2", "Db3 Ab3 Db4 F4"), ("G1", "G2 D3 G3 C4"),
	      ("C2", "C3 G3 Eb4 G4"), ("F1", "F2 C3 Ab3 C4"), ("F#1", "F#2 C3 A3 Eb4"), ("G1", "G2 D3 B3 D4")]
	mel = [(0, 3, "Eb4"), (3, 2, "D4"), (5, 1, "Eb4"), (6, 6, "C4"), (12, 3, "F4"), (15, 2, "Eb4"), (17, 1, "F4"), (18, 6, "D4"),
	       (24, 3, "G4"), (27, 3, "Eb4"), (30, 3, "Ab4"), (33, 3, "C5"), (36, 6, "A4"), (42, 6, "B4")]
	for sec, n, g in ((V, 8, .7), (F, 10, 1)):
		for i in range(n):
			b, v = ch[i % 8] if i < 8 else ch[i % 2]
			mx.add("sub", sec(i), reese(m(b), bar * .95, .8 * g, .35))
			for k in notes(v):
				mx.add("choir", sec(i), choir(k + (12 if g == 1 else 0), bar * .95, g, "ah" if g == 1 else "oh"), .6)
				mx.add("strings", sec(i), strings(k, bar * .95, g), .55 * g)
			hits = ((0, 1, 56), (3, .7, 72), (5, .6, 72)) if g < 1 else ((0, 1, 54), (1, .5, 80), (2, .6, 80), (3, 1, 60), (4, .6, 80), (4.5, .6, 80), (5, .8, 70))
			for x, vv, tn in hits:
				mx.add("taiko", sec(i, x), taiko(vv, tn, .6, int(x)), 1)
			if g == 1:
				for s in range(12):
					mx.add("spic", sec(i, s / 2), spic(notes(v)[(0, 1, 2, 3, 2, 1)[s % 6]], .9 if s % 6 == 0 else .55))
				if i % 2 == 0:
					mx.add("crash", sec(i), crash(.8, 4, i)), mx.add("metal", sec(i), metal(.9, 220, 2, i))
		theme(mx, "brass" if g == 1 else "strings", lambda x: sec(0, x), mel, brass if g == 1 else strings, 0 if g == 1 else 12, g)
		if g == 1:
			theme(mx, "choir", lambda x: sec(0, x), mel, choir, 12, 1)
	mx.add("boom", V(0), boom(.9, 30, 90, 4)), mx.add("boom", F(0), boom(1, 30, 100, 4)), mx.add("riser", V(5), riser(3 * bar, 1, tone=43))
	mx.add("boom", E(0), boom(1.1, 27, 100, 6)), mx.add("crash", E(0), crash(1, 5))
	for k in notes("C2 G2 C3 G3 C4"):
		mx.add("choir", E(0), choir(k, 4.0, 1, "ah", .05, 2)), mx.add("strings", E(0), strings(k, 4, 1, 1, .05, 2), .7)
	mx.add("metal", E(1, 3), metal(.7, 196, 3.5))
	return tp, mx


if __name__ == "__main__":
	out = sys.argv[1]
	for k in sys.argv[2:] or "abc":
		t0 = time.time()
		tp, mx = {"a": sketch_a, "b": sketch_b, "c": sketch_c}[k]()
		print("sketch", k, round(tp.end, 1), "s")
		_, y, info = master(mx.render(True), end_fade=2.0)
		name = {"a": "sketch-a-dome", "b": "sketch-b-undercity", "c": "sketch-c-ash-cathedral"}[k]
		sf.write(f"{out}/{name}.wav", y.T, SR, subtype="PCM_24")
		print(name, round(lufs(y), 2), "LUFS", round(20 * np.log10(true_peak(y)), 2), "dBTP", info, round(time.time() - t0, 1), "s", flush=True)
