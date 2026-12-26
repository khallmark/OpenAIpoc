# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "numba", "soundfile"]
# ///
"""Render the OpenApoc New Year trailer score: master, four stems and cue sheet.

  uv run render.py --out OUT                       the delivered version
  uv run render.py --out OUT --set fly.bars=16     more bars in a section
  uv run render.py --out OUT --fit fly=31.5        section lasts 31.5 s; tempo moves to fit
  uv run render.py --out OUT --cues-only           print timings without rendering
"""
import argparse
import json
import time

import soundfile as sf

from parts import *

# The whole form. Change bars or bpm here or with --set.
FORM = [
    dict(name="static", title="Static", use="Radio voices over the dead city", bars=6, bpm=72.0),
    dict(name="reveal", title="First reveal", use="Mega-Primus appears; main theme", bars=6, bpm=72.0),
    dict(name="fly", title="Flyover", use="Flyovers; second theme, a layer added every four bars", bars=12, bpm=108.0),
    dict(name="surge", title="Surge", use="Accelerating run into the drop", bars=4, bpm=108.0, bpm_end=144.0),
    dict(name="city", title="City fight", use="Hard drop; hovercar and street combat", bars=12, bpm=144.0),
    dict(name="battle", title="Battle", use="Main theme over the fight, then a dead stop", bars=8, bpm=144.0),
    dict(name="breath", title="Breath", use="Near silence; one line of radio fits", bars=2, bpm=72.0),
    dict(name="finale", title="Finale", use="Full theme a minor third higher", bars=16, bpm=144.0),
    dict(name="title", title="Title", use="Last hit and tail", bars=3, bpm=72.0),
]
EVEN = ("fly", "battle", "finale")

# Second theme, "Skyline": six chords of two bars, melody in beats per chord.
SKY_CH = [("D2", "D3 A3 D4 F4"), ("Bb1", "D3 Bb3 D4 F4"), ("F1", "C3 A3 C4 F4"), ("Eb1", "Eb3 Bb3 Eb4 G4"),
          ("G1", "D3 Bb3 D4 G4"), ("A1", "E3 A3 C#4 E4")]
SKY = [[(0, 3, "A4"), (3, 3, "D5"), (6, 2, "E5")], [(0, 4, "F5"), (4, 2, "D5"), (6, 2, "Bb4")],
       [(0, 3, "C5"), (3, 3, "F5"), (6, 2, "G5")], [(0, 5, "A5"), (5, 1, "G5"), (6, 2, "Eb5")],
       [(0, 3, "D5"), (3, 3, "G5"), (6, 2, "A5")], [(0, 4, "A5"), (4, 2, "E5"), (6, 2, "C#5")]]
# Upper line for the finale, slow beats per bar of the main theme.
COUNTER = [[(0, 2, "F5"), (2, 2, "E5")], [(0, 4, "D5")], [(0, 2, "D5"), (2, 2, "G5")], [(0, 4, "E5")],
           [(0, 2, "F5"), (2, 2, "A5")], [(0, 2, "A5"), (2, 2, "G5")], [(0, 4, "G5")], [(0, 2, "A5"), (2, 2, "C#6")]]
DOME = DOME1 + DOME2


def bar_of(mel, i):
	"""Notes of slow bar i, with beats relative to that bar."""
	return [(b - 4 * i, d, k) for b, d, k in mel if 4 * i <= b < 4 * i + 4]


def hand(s, key):
	"""Uneven accents of a two-handed roll."""
	return (1, .55, .78, .6)[s % 4] * rng("roll", key, s).uniform(.88, 1.1)


class Score:
	def __init__(self, form):
		self.tp = Tempo(form)
		self.mx = Mix(self.tp.end)
		channels(self.mx, self.tp.by["city"]["bpm"])

	def sec(self, name):
		d = self.tp.by[name]
		return d["bars"], (lambda b, x=0.0: self.tp.at(name, b, x)), 60 / d["bpm"]

	def tune(self, track, at, bar, mel, voice, beats=1, shift=0, vel=1.0, g=1.0, legato=.97, **kw):
		"""One bar of melody; beats=2 plays slow beats over a double-time bar pair."""
		for b, d, k in mel:
			t0, t1 = at(bar, b * beats), at(bar, (b + d) * beats)
			self.mx.add(track, t0, voice(m(k) + shift, round((t1 - t0) * legato, 3), vel, **kw), g)

	def swell(self, t, sec, g=1.0, var=0):
		self.mx.add("rev", t - sec, reverse(crash(1, max(3.5, sec), var, 900), sec), g)

	# ------------------------------------------------------------ sections
	def static(self):
		mx = self.mx
		n, at, q = self.sec("static")
		end = at(n)
		mx.hit(at(0), "section", 1, "Static begins from black")
		mx.add("wind", 0, fade(wind(end + 2, 1, 130, 520), 3, 2.5), 1.5)
		mx.add("drone", 0, strings(m("D2"), round(end - .5, 3), .7, .35, 5, 2.5))
		mx.add("drone", at(2), strings(m("A1"), round(end - at(2) - .5, 3), .55, .4, 4, 2.5))
		mx.add("drone", at(n - 2), strings(m("Eb2"), round(at(1) * 1.7, 3), .5, .4, 4, 1.5), .8)
		# High shimmer sits above speech, piano and drone below it.
		mx.add("glass", 0, glass(tuple(notes("A7 D8 G#8")), round(end + 1, 3)), .55)
		bits = {0: [(2, "D3")], 1: [(0, "A3")], 2: [(2, "D3"), (3.5, "A3")], 3: [(0, "Bb3")], 4: [(0, "D3"), (1.5, "A3"), (3, "Bb3")], 5: [(0, "G#3")]}
		for i in range(n):
			for x, k in bits[(i - n) % 6]:
				t = at(i, x)
				mx.add("piano", t, piano(m(k), .55), 1)
				mx.add("piano", t + .012, piano(m(k) - 12, .4), .6)
				if x == 0 and i:
					mx.hit(t, "accent", .3, f"Lone piano note {k}")
			if i % 2 == 1:
				mx.add("metal", at(i, 2), metal(.5, 174, 4, i), .55, (-.6, .5, -.2)[i // 2 % 3])
			for x in (0, .45):
				mx.add("sub", at(i, x), taiko(.5, 41, .35, 9), .35 + .12 * i)
		mx.add("choir", at(n - 2), choir(m("D4"), round(2 * 4 * q, 3), .4, "oo", 3, 1), .5)
		mx.add("choir", at(n - 1), choir(m("Eb4"), round(4 * q, 3), .4, "oo", 2, 1), .5)
		self.swell(end, 3.0, .9)
		mx.add("riser", end - 4.5, riser(4.42, .55, 120, 3000, 1))

	def reveal(self):
		mx = self.mx
		n, at, q = self.sec("reveal")
		t = at(0)
		mx.hit(t, "impact", .85, "FIRST REVEAL: brass, choir and boom together")
		mx.add("boom", t, boom(1.1, 29, 95, 5))
		mx.add("crash", t, crash(1, 5, 1))
		mx.add("metal", t, metal(.9, 147, 4, 1))
		mx.add("braam", t, braam(tuple(notes("D1 D2 A2")), 2.6), .7)
		theme_bars = min(4, max(1, n - 2)) if n < 6 else 4
		for i in range(n):
			j = i if i < theme_bars else (0, 1)[(i - theme_bars) % 2]
			ro, v = DOME_CH[j]
			v = notes(v)
			soft = i >= theme_bars
			d = round(4 * q * .98, 3)
			mx.add("sub", at(i), reese(m(ro), d, .7 if soft else 1, .35))
			for k in v:
				mx.add("strings", at(i), strings(k + (0 if soft else 12), d, .8, 1 if soft else 1.7, .3), .5 if soft else .6)
				if not soft:
					mx.add("choir", at(i), choir(k, d, .85, "ah", .15), .75)
			if not soft:
				self.tune("brass", at, i, bar_of(DOME, j), brass, vel=1, g=1.1, bright=1.6)
				self.tune("brass", at, i, bar_of(DOME, j), brass, shift=-12, vel=.8, g=.7)
				self.tune("choir", at, i, bar_of(DOME, j), choir, shift=12, vel=.7, g=.5, vow="oh")
				for x, vv, tn in ((0, 1, 54), (2.5, .5, 74), (2.75, .55, 70), (3, .8, 62), (3.5, .6, 70)):
					mx.add("taiko", at(i, x), taiko(vv, tn, .7, int(x * 4)))
				if i:
					mx.add("boom", at(i), boom(.6, 31, 80, 3, i))
					mx.hit(at(i), "accent", .6, "Drum and chord change")
				if i % 2 == 0 and i:
					mx.add("crash", at(i), crash(.8, 4.5, i))
				# Sixteenth-note shimmer: city lights over the big chords.
				for s in range(16):
					mx.add("arp2", at(i, s / 4), pluck(v[(3, 1, 2, 0, 2, 1)[s % 6]] + 24, .8 if s % 4 == 0 else .55, .9, .12), .55, .7 * (-1) ** s)
				if j == 1:
					mx.add("bell", at(i), bell(m("G#5"), .6, 4))
			else:
				# Triplets at 72 equal the flyover's eighth notes at 108.
				for s in range(12):
					u = (i - theme_bars + s / 12) / max(1, n - theme_bars)
					k = v[(0, 2, 3, 1, 3, 2)[s % 6]] + 12
					mx.add("arp", at(i, s / 3), pluck(k, .7, round(.12 + .3 * u, 2)), .4 + .6 * u, .5 * np.sin(s))
				mx.add("taiko", at(i), taiko(.6, 58, .7))
				self.tune("bell", at, i, [(1, 2, "A5"), (2.5, 1, "Bb5" if j else "D6")], lambda k, d, v: bell(k, .5, 3), g=.7)
		self.swell(at(n), 2.0, .5, 2)

	def fly(self):
		mx = self.mx
		n, at, q = self.sec("fly")
		N = n // 2
		mx.hit(at(0), "section", .6, "Flyover pulse starts")
		mx.add("boom", at(0), boom(.7, 34, 90, 3))
		lead = []
		for i in range(n):
			lay = 3 * i / n  # 0..3, thirds of the section
			c = (i // 2 - N) % 6
			ro, v = SKY_CH[c]
			v = notes(v)
			root = m(ro) if m(ro) >= 31 else m(ro) + 12
			for s in range(16):
				# Second bar of each chord turns the figure over and moves its accents.
				odd = i % 2
				acc = s in ((0, 3, 6, 8, 11, 14), (0, 3, 6, 9, 12, 14))[odd]
				k = v[((0, 2, 1, 3, 2, 0, 3, 1), (3, 1, 2, 0, 1, 3, 0, 2))[odd][s % 8]] + (24 if s in ((3, 11), (6, 9, 12))[odd] else 12)
				mx.add("arp", at(i, s / 4), pluck(k, .95 if acc else .5, round(.22 + .2 * lay, 1)), 1, .6 * np.sin(s * 1.9))
				if acc:
					mx.add("moog", at(i, s / 4), moog(root, .17, 1, round(.5 + .3 * lay, 1)))
				if lay >= 1:
					mx.add("spic", at(i, s / 4), spic(v[((0, 0, 1, 0, 0, 1, 2, 1), (0, 1, 0, 2, 1, 0, 3, 2))[odd][s % 8]], .9 if acc else .5), .55 + .2 * lay, -.4)
				if lay >= .5:
					mx.add("hat", at(i, s / 4), hat(1, .03, var=s % 4), (.9 if s % 4 == 2 else .4) * min(1, .4 + .3 * lay), .3)
			for x in range(4):
				if lay >= 2 or x % 2 == 0:
					mx.add("kick", at(i, x), kick(1, 48, .22), .75 + .08 * lay)
					mx.duck(at(i, x), .8)
			if lay >= 1:
				for x, vv, tn in ((0, .9, 58), (1.5, .6, 72), (3, .7, 66)):
					mx.add("taiko", at(i, x), taiko(vv, tn, .5, int(x)), .8)
			if lay >= 2:
				for x in (1, 3):
					mx.add("snare", at(i, x), snare(.9, 180, .15), .75)
			if i % 2 == 0:
				d = round(8 * q * .98, 3)
				for k in v:
					mx.add("strings", at(i), strings(k, d, .8, 1, .3), .5)
					if lay >= 2:
						mx.add("choir", at(i), choir(k + 12, d, .8, "ah"), .55)
				mel = SKY[c]
				if i >= 2:
					lead += [(at(i, b) - at(0), at(i, b + d2) - at(i, b), m(k), .75 + .08 * lay) for b, d2, k in mel]
				if i >= 2 and lay < 2:
					self.tune("choir", at, i, mel, choir, vel=.8, g=.6, vow="oh", att=.15)
				if lay >= 1:
					self.tune("strings", at, i, mel, strings, shift=0, vel=1, g=1.0, bright=1.3, att=.12)
				if lay >= 2:
					self.tune("brass", at, i, mel, brass, shift=-12, vel=.8, g=.75)
			if i and i % 4 == 0:
				mx.add("crash", at(i), crash(.8, 3, i))
				mx.add("boom", at(i), boom(.6, 34, 90, 3, i))
				self.swell(at(i), 1.1, .5, i)
				mx.hit(at(i), "cut", .65, "New layer enters")
			elif i and i % 2 == 0:
				mx.hit(at(i), "cut", .4, "Chord change")
		if lead:
			mx.add("lead", at(0), line(lead, bright=.75, vib=14), .6)

	def surge(self):
		mx = self.mx
		n, at, q = self.sec("surge")
		end = at(n)
		stop = at(n - 1, 3)
		mx.hit(at(0), "cut", .7, "Surge: tempo starts to climb")
		mx.add("crash", at(0), crash(.9, 3, 4))
		chords = ["A2 E3 G3 C#4", "Bb2 E3 G3 C#4", "B2 F3 G#3 D4", "C#3 G3 Bb3 E4"]
		lead = []
		for i in range(n):
			v = notes(chords[(i - n) % 4])
			u = i / n
			for s in range(16):
				if i == n - 1 and s >= 12:
					break
				t = at(i, s / 4)
				w = u + s / 16 / n
				k = v[s % 4] + 12
				mx.add("spic", t, spic(k, .95 if s % 4 == 0 else .7), .8 + .4 * w)
				mx.add("arp", t, pluck(k + 12, .8, round(.5 + .5 * w, 1)), .9)
				mx.add("moog", t, moog(33, .1, 1, round(.6 + .5 * w, 1)), .8 if s % 2 == 0 else .45)
				if s % 2 == 0 or i >= n // 2:
					mx.add("snare", t, snare(.8, 165 + 20 * w, .13, .4, (s * 5 + i) % 7), (.12 + .55 * w ** 1.4) * hand(s, i))
				if s % (4 if i < n // 2 else 2) == 0:
					mx.add("taiko", t, taiko(.9, 60 + 14 * w, .4, s % 3), .85 + .4 * w)
				if s % 4 == 0:
					mx.add("kick", t, kick(1, 48, .2), .85), mx.duck(t, .7)
			d = round(at(i, 4 if i < n - 1 else 3) - at(i), 3)
			for k in v:
				mx.add("choir", at(i), choir(k + 12, d, .9, "ah", .15, .12), .5 + .3 * u)
				mx.add("strings", at(i), strings(k + 12, d, 1, 1.2, .15, .12), .6)
			mx.add("braam", at(i), braam((v[0] - 12, v[0]), round(d * .8, 3), .8, i), .45 + .2 * u)
			lead.append((at(i) - at(0), d, v[3] + 12, .9))
			if i:
				mx.hit(at(i), "cut", .5 + .08 * i, "Rising chord; cut faster each bar")
		mx.add("lead", at(0), line(lead, .25, 10, 1.2, rel=.1), .6)
		mx.add("riser", at(0), riser(stop - at(0), 1.3, 200, 9500, 3, 45))
		mx.hit(stop, "silence", .8, "Everything stops for one beat before the drop")
		mx.add("metal", stop, metal(.7, 262, 1.2, 8), .8)

	RIFF = [[(0, .7, 0), (.75, .3, 0), (1.5, .4, 3), (2, .4, 0), (2.75, .3, 0), (3.25, .6, 1)],
	        [(0, .7, 0), (.75, .3, 0), (1.5, .4, 6), (2, .4, 5), (2.75, .3, 3), (3.25, .6, -2)],
	        [(0, .7, 0), (.75, .3, 0), (1.5, .4, 3), (2, .4, 0), (2.5, .2, 12), (2.75, .3, 0), (3.25, .6, 1)],
	        [(0, .4, 0), (.5, .4, 6), (1, .4, 5), (1.75, .3, 3), (2.5, .4, 1), (3, .9, -2)]]

	def city(self):
		mx = self.mx
		n, at, q = self.sec("city")
		mx.hit(at(0), "impact", 1, "THE DROP: hardest cut in the film")
		mx.add("boom", at(0), boom(1.2, 31, 130, 3))
		mx.add("crash", at(0), crash(1, 4, 2))
		mx.add("metal", at(0), metal(1, 233, 2, 3))
		stabs = ["D2 A2 D3 F3", "D2 A2 D3 G#3", "Bb1 F2 Bb2 D3", "Eb2 Bb2 Eb3 A3", "D2 A2 F3 A3", "A1 E2 C#3 G3"]
		call = [(0, .45, "D4"), (.75, .45, "A4"), (1.5, .7, "Bb4"), (2.5, 1.4, "G#4")]
		for i in range(n):
			part = 3 * i // n
			last = i == n - 1
			# Two bars where the floor drops out, so the battle lands harder.
			thin = n >= 6 and i >= n - 2
			if thin:
				pat = dict(K="................", S="........x..x.xxx" if last else "................", g="..x....x..x....x", h="x...x...x...x...")
				if not last:
					mx.hit(at(i), "cut", .8, "Fight falls away for two bars; slow motion or a wide shot")
					mx.add("boom", at(i), boom(.8, 29, 90, 3, 8))
			else:
				pat = FILLS[0] if i % 8 == 7 else FILLS[1] if i % 8 == 3 else BREAKS[(i * 3 + part) % 4]
			breakbeat(mx, at, i, pat, .8 if thin else 1.05, .8 if thin else 1 + .1 * part)
			base = 26 + ((-4, -4, 1, 1)[i % 4] if part == 1 else 0)
			for b, d, k in () if thin else self.RIFF[i % 4]:
				kk = base + k
				mx.add("bass", at(i, b), reese(kk if kk >= 28 else kk + 12, round(d * q, 3), 1, round(1 - .14 * part, 2), round((i * .2) % 1, 2)))
			if i % 2 == 0:
				ch = tuple(notes(stabs[(i // 2) % 6]))
				mx.add("braam", at(i), braam(ch, round(2.2 * q, 3), 1, i % 4), .95)
				mx.add("crash", at(i), crash(.7, 2.4, i), .8 if i else 0)
				if i and not thin:
					mx.hit(at(i), "cut", .75, "Brass stab on the downbeat")
				if not thin and i + 1 < n:
					mx.add("braam", at(i + 1, 1.5), braam(ch, round(.45 * q, 3), .9, 5), .7)
					mx.add("braam", at(i + 1, 2.25), braam(ch, round(.45 * q, 3), .9, 6), .6)
					mx.hit(at(i + 1, 1.5), "accent", .5, "Off-beat double stab, first of two")
			for x, vv, p in ((2.5, .6, .5), (3.75, .45, -.6)) if i % 2 else ((1.75, .5, -.5),):
				mx.add("metal", at(i, x), metal(vv, (330, 415, 277)[i % 3], .8, i % 5), .8, p)
			if part >= 1:
				for s in range(16):
					seq = (0, 12, 0, 6, 0, 12, 13, 0, 0, 12, 0, 6, 5, 12, 1, 0)[s]
					mx.add("acid", at(i, s / 4), acid(38 + seq + (base - 26), .085, 1 if s % 3 == 0 else .5, round(.1 + .35 * (i - n / 3) / n * 1.5, 2)), .45 + .12 * part)
			if part == 1 and i % 2 == 1 or part == 2 and i % 2 == 0:
				self.tune("brass", at, i, call, brass, shift=12 if part == 2 else 0, vel=1, g=.8, bright=1.0, rel=.12)
				self.tune("choir", at, i, call, choir, shift=12, vel=1, g=.6, vow="oh", att=.05, rel=.2)
				self.tune("strings", at, i, call, strings, shift=12, vel=1, g=.5, att=.04, rel=.2)
			if part == 2:
				v = notes(("D3 A3 D4 F4", "D3 A3 D4 G#4", "Eb3 Bb3 Eb4 G4", "E3 A3 C#4 G4")[i % 4])
				for s in range(16):
					mx.add("spic", at(i, s / 4), spic(v[(0, 1, 2, 3, 2, 1, 3, 1)[s % 8]] + 12, .95 if s % 3 == 0 else .55), .45 if thin else .8)
				for x in () if thin else (0, .75, 1.5, 2.5, 3):
					mx.add("taiko", at(i, x), taiko(.8, 64, .4, int(x * 2)), .6)
		self.swell(at(n), 1.2, .6, 5)

	def battle(self):
		mx = self.mx
		n, at, q = self.sec("battle")
		N = n // 2
		end = at(n)
		mx.hit(at(0), "impact", .9, "Main theme returns over the fight")
		mx.add("boom", at(0), boom(1, 32, 110, 3))
		for i in range(n):
			j = (i // 2 - N) % 4
			ro, v = DOME_CH[j]
			v = notes(v)
			root = m(ro) if m(ro) >= 28 else m(ro) + 12
			last = i == n - 1
			breakbeat(mx, at, i, FILLS[1] if last else BREAKS[(i + 1) % 4], 1.05, 1.2, seed=3)
			for s in range(8):
				o = 12 if s in (3, 6) else 0
				if not (last and s >= 6):
					mx.add("bass", at(i, s / 2), reese(root + o, round(.43 * q, 3), 1, 1.15, round((s / 8 + i * .13) % 1, 1)))
			for s in range(16):
				if last and s >= 12:
					break
				mx.add("spic", at(i, s / 4), spic(v[(0, 2, 1, 3, 2, 1, 3, 2)[s % 8]] + 12, .95 if s % 3 == 0 else .6), .9)
				if s % 2 == 0:
					mx.add("arp2", at(i, s / 4), pluck(v[(3, 1, 2, 0)[s // 2 % 4]] + 24, .8, .7), .8, .6 * (-1) ** (s // 2))
			for x in ((0, .75, 1.5, 2, 2.75, 3.5) if i % 2 else (0, 1.5, 3, 3.25)):
				mx.add("taiko", at(i, x), taiko(.9, 58 if x == 0 else 70, .45, int(x * 2)), .75)
			if i % 2 == 0:
				d = round((8 if i < n - 2 else 7) * q, 3)
				for k in v:
					mx.add("choir", at(i), choir(k + 12, d, 1, "ah", .08, .15), .8)
					mx.add("strings", at(i), strings(k + 12, d, 1, 1.2, .08, .15), .45)
				mel = bar_of(DOME, j)
				if i == n - 2:
					mel = [(b, d2, k) for b, d2, k in mel if b < 3]
				self.tune("brass", at, i, mel, brass, 2, 0, 1, 1.15, bright=1.4, rel=.15)
				self.tune("brass", at, i, mel, brass, 2, 12, .8, .65, bright=1.2, rel=.15)
				self.tune("lead", at, i, mel, lambda k, d3, v: line([(0, d3, k, v)], bright=1.3, rel=.15), 2, 12, .9, .6)
				mx.add("crash", at(i), crash(.9, 2.6, i))
				if i:
					mx.hit(at(i), "cut", .8, "Theme chord change")
		mx.add("riser", at(n - 2), riser(end - at(n - 2), 1, 300, 8000, 6, 50))
		mx.hit(at(n - 1, 2), "accent", .7, "Drum fill starts; fast cuts")

	def breath(self):
		mx = self.mx
		n, at, q = self.sec("breath")
		end = at(n)
		t = at(0)
		mx.hit(t, "silence", .9, "Dead stop: one low hit, then near silence")
		mx.add("boom", t, boom(.75, 27, 80, 4, 3))
		mx.add("wind", t, fade(wind(end - t, 3, 120, 450), .8, .5), 1.3)
		for b, k in ((1, "D4"), (2.5, "A4"), (3.5, "Bb4")):
			mx.add("piano", at(n - 2, b), piano(m(k), .5), .95)
		g = at(n - 1, 0)
		mx.add("piano", g, piano(m("G#4"), .6), 1.1)
		mx.add("piano", g, piano(m("G#3"), .4), .6)
		mx.hit(g, "accent", .4, "The hanging note that turns the key; good for a face or a held frame")
		for i in range(n):
			for x in (0, .45):
				if i or x:
					mx.add("sub", at(i, x), taiko(.5, 41, .35, 9), .8)
		d = round(4 * q * .95, 3)
		for k in notes("F3 Ab3 C4"):
			mx.add("choir", g, choir(k, d, .5, "oo", 1.4, .1), .5)
		mx.add("drone", g, strings(m("F2"), d, .6, .5, 2, .1))
		self.swell(end, min(2.6, 3 * q), 1.1, 6)
		mx.add("riser", end - 2.2, riser(2.12, .8, 200, 7000, 8, 41))

	def finale(self):
		mx = self.mx
		n, at, q = self.sec("finale")
		N = n // 2
		up = 3  # D minor -> F minor
		mx.hit(at(0), "impact", 1, "FINALE: widest shot; theme in the new key")
		mx.add("boom", at(0), boom(1.2, 29, 120, 4, 4))
		mx.add("metal", at(0), metal(1, 175, 3, 2))
		lead = []
		for i in range(n):
			j = (i // 2 - N) % 8
			ro, v = DOME_CH[j]
			v = [k + up for k in notes(v)]
			root = m(ro) + up
			root = root if root >= 28 else root + 12
			second = i >= n - 8
			closing = i >= n - 2
			last = i == n - 1
			if second:
				breakbeat(mx, at, i, FILLS[i % 2] if closing else BREAKS[(i * 3 + 2) % 4], 1.08, 1.25, seed=7)
			else:
				# Half-time: one huge backbeat a bar, the break saved for the second half.
				for x in ((0, 2.75) if i % 2 == 0 else (0, .75, 3.5)):
					mx.add("kick", at(i, x), kick(1, 46, .3), 1.05), mx.duck(at(i, x), .9)
				mx.add("snare", at(i, 2), snare(1, 165, .24, 1), 1.15)
				mx.add("taiko", at(i, 2), taiko(1, 78, .5, 2), .7)
				for s in range(8):
					mx.add("hat", at(i, s / 2), hat(1, .07 if s % 2 else .03, var=s % 4), .9 if s % 2 else .55, .2)
			for s in range(16):
				acc = s in (0, 3, 6, 10, 12)
				if acc or (s % 2 == 0 and second):
					mx.add("taiko", at(i, s / 4), taiko(1 if acc else .5, 56 if s == 0 else 72, .45, s % 4), .8)
				mx.add("spic", at(i, s / 4), spic(v[(0, 2, 3, 1, 2, 3, 1, 3)[s % 8]] + 12, .95 if acc else .6), .95)
				if s % 2 == 0:
					mx.add("arp2", at(i, s / 4), pluck(v[(0, 2, 1, 3)[s // 2 % 4]] + 24, .85, .8), .85, .65 * (-1) ** (s // 2))
				if closing:
					w = (i - (n - 2)) / 2 + s / 32
					mx.add("snare", at(i, s / 4), snare(.9, 165 + 20 * w, .14, .35, (s * 5 + i) % 7), (.18 + .5 * w) * hand(s, i + 50))
			for s in range(8):
				mx.add("bass", at(i, s / 2), reese(root + (12 if s in (3, 6) and second else 0), round(.44 * q, 3), 1, 1.1 if second else .85, round((s / 8 + i * .1) % 1, 1)))
			if i % 2 == 0:
				d = round(8 * q * .985, 3)
				for k in v:
					mx.add("choir", at(i), choir(k + 12, d, 1, "ah", .08, .3), .85)
					mx.add("strings", at(i), strings(k, d, 1, 1.2, .1, .3), .5)
				mel = bar_of(DOME, j)
				self.tune("brass", at, i, mel, brass, 2, up, 1, 1.45, bright=1.5, rel=.25)
				self.tune("brass", at, i, mel, brass, 2, up - 12, 1, .5, bright=1.3, rel=.25)
				self.tune("choir", at, i, mel, choir, 2, up + 12, 1, .8, vow="ah", att=.06, rel=.3)
				self.tune("strings", at, i, COUNTER[j], strings, 2, up + 12, 1, .8, bright=1.3, att=.1, rel=.3)
				if second:
					self.tune("brass", at, i, mel, brass, 2, up + 12, .85, .7, bright=1.2, rel=.2)
				lead += [(at(i, b * 2) - at(0), at(i, (b + d2) * 2) - at(i, b * 2), m(k) + up + 12, .9) for b, d2, k in COUNTER[j]]
				mx.add("braam", at(i), braam((root, root + 12, root + 19), round(3 * q, 3), .9, j), .45)
				mx.add("crash", at(i), crash(1, 3, i))
				if i == n - 8:
					mx.add("boom", at(i), boom(1.1, 30, 120, 3, 5))
					mx.hit(at(i), "impact", .95, "Break returns; second half of the finale")
				elif i:
					mx.hit(at(i), "cut", .8, "Theme chord change")
		mx.add("lead", at(0), line(lead, .06, 16, 1.1), .6)
		mx.add("riser", at(n - 4), riser(at(n) - at(n - 4) - .04, .8, 250, 7500, 9, 53))
		mx.hit(at(n - 2), "accent", .8, "Final roll: fastest cutting")

	def title(self):
		mx = self.mx
		n, at, q = self.sec("title")
		t = at(0)
		mx.hit(t, "impact", 1, "LAST HIT: title card")
		mx.add("boom", t, boom(1.3, 26, 130, 6, 6))
		mx.add("kick", t, kick(1, 44, .4))
		mx.add("taiko", t, taiko(1, 50, 1.1, 5))
		mx.add("crash", t, crash(1, 6, 7))
		mx.add("metal", t, metal(1, 175, 5, 6), 1.1)
		mx.add("braam", t, braam(tuple(notes("F1 F2 C3 F3")), 2.6, 1, 9), 1.1)
		for k in notes("F3 C4 F4 C5 F5"):
			mx.add("choir", t, choir(k, 2.6, 1, "ah", .03, 2.5), .8)
			mx.add("strings", t, strings(k, 2.8, 1, 1.1, .03, 2.5), .6)
		for k in notes("F3 C4 F4"):
			mx.add("brass", t, brass(k, 2.0, 1, 1.4, 1.5), .9)
		u = tt(ns(8.5))
		mx.add("sub", t, pan(fade(np.sin(TAU * hz(29) * u) * np.exp(-u / 1.7), .004, 1.5), 0), .9)
		for b, k in ((4, "F5"), (5.5, "C6"), (6.5, "Db6"), (7.5, "B5")):
			mx.add("bell", at(0, b), bell(m(k), .6, 5), 1.0)
		mx.hit(at(0, 4), "accent", .3, "Glass bell repeats the theme; release date or logo line")
		mx.hit(at(0, 7.5), "accent", .3, "Last note, left unresolved")


def cue_sheet(sc, info):
	tp = sc.tp
	secs, bars, tempo = [], [], []
	for d in tp.s:
		secs.append(dict(name=d["name"], title=d["title"], use=d["use"], start=round(d["start"], 4), end=round(d["end"], 4),
		                 length=round(d["end"] - d["start"], 4), bars=d["bars"], bpm_start=d["bpm"], bpm_end=d["bpm_end"],
		                 key="F minor" if d["name"] in ("finale", "title") else "D minor"))
		tempo.append(dict(time=round(d["start"], 4), bar=d["first_bar"] + 1, bpm=d["bpm"], bpm_end=d["bpm_end"],
		                  curve="constant" if d["bpm"] == d["bpm_end"] else "linear in beats", time_signature="4/4"))
		for i in range(d["bars"]):
			bars.append(dict(bar=d["first_bar"] + i + 1, section=d["name"], time=round(tp.at(d["name"], i), 4),
			                 beats=[round(tp.at(d["name"], i, b), 4) for b in range(4)]))
	return dict(title="Mega-Primus (OpenApoc New Year trailer)", units="seconds from the first sample", sample_rate=SR,
	            duration=round(tp.end, 4), tempo_map=tempo, sections=secs, bars=bars,
	            hits=sorted(sc.mx.hits, key=lambda h: (h["time"], -h["strength"])),
	            hit_kinds=dict(impact="cut or explosion exactly here", cut="strong place for a picture cut",
	                           accent="smaller sync point", silence="sound stops", section="section start"), measured=info)


def build(sets=(), fits=(), form=None):
	form = [dict(d) for d in (form or FORM)]
	by = {d["name"]: d for d in form}
	for s in sets:
		key, val = s.split("=")
		name, field = key.split(".")
		if name not in by or field not in ("bars", "bpm", "bpm_end"):
			raise SystemExit(f"--set {s}: use SECTION.bars, .bpm or .bpm_end; sections: {', '.join(by)}")
		by[name][field] = int(val) if field == "bars" else float(val)
	for s in fits:
		name, sec = s.split("=")
		if name not in by:
			raise SystemExit(f"--fit {s}: sections: {', '.join(by)}")
		k = Tempo([by[name]]).end / float(sec)
		if not .85 <= k <= 1.15:
			print(f"warning: {name} needs {k:.2f}x tempo; change {name}.bars first")
		for f in ("bpm", "bpm_end"):
			if f in by[name]:
				by[name][f] *= k
	for d in form:
		if d["bars"] < 2 or (d["name"] in EVEN and d["bars"] % 2):
			raise SystemExit(f"{d['name']}.bars={d['bars']}: needs at least 2" + (" and an even number" if d["name"] in EVEN else ""))
	return Score(form)


# Section gain rides in dB: the loudness shape of the whole piece. A pair is start and end.
RIDE = dict(static=-3, reveal=-.5, fly=-1.5, surge=(.8, -1.8), city=1, battle=.5, breath=-3.5, finale=.5, title=2.5)
# Seconds of near silence just before a hit, so the hit reads as louder.
GAP = dict(surge=.30, finale=.16)

if __name__ == "__main__":
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument("--out", default="out")
	ap.add_argument("--set", action="append", default=[], metavar="SECTION.FIELD=VALUE")
	ap.add_argument("--fit", action="append", default=[], metavar="SECTION=SECONDS")
	ap.add_argument("--lufs", type=float, default=-14.0)
	ap.add_argument("--cues-only", action="store_true")
	a = ap.parse_args()
	t0 = time.time()
	sc = build(a.set, a.fit)
	for d in sc.tp.s:
		print(f"{d['start']:8.3f} -> {d['end']:8.3f}  {d['name']:7s} {d['bars']:3d} bars  {d['bpm']:.2f}" + (f" -> {d['bpm_end']:.2f}" if d["bpm"] != d["bpm_end"] else ""))
	if a.cues_only:
		raise SystemExit
	import os
	os.makedirs(a.out, exist_ok=True)
	for d in FORM:
		getattr(sc, d["name"])()
	print("composed", round(time.time() - t0, 1), "s", flush=True)
	stems = sc.mx.render(True)
	ride = []
	for d in sc.tp.s:
		lv, gap = RIDE[d["name"]], GAP.get(d["name"], 0)
		a0, lv = lv if isinstance(lv, tuple) else (lv, lv)
		ride += [(max(0, d["start"] - .008), a0), (d["end"] - gap - .02, lv)]
		if gap:
			ride += [(d["end"] - gap + .03, lv - 16), (d["end"] - .012, lv - 16)]
	stems, mix, info = master(stems, a.lufs, end_fade=3.0, ride=ride)
	info = dict(integrated_lufs=round(float(lufs(mix)), 2), true_peak_dbtp=round(float(20 * np.log10(true_peak(mix))), 2), **{k: round(v, 2) for k, v in info.items()})
	sf.write(f"{a.out}/mega-primus-master.wav", mix.T, SR, subtype="PCM_24")
	for k, x in stems.items():
		sf.write(f"{a.out}/mega-primus-stem-{k}.wav", x.T, SR, subtype="PCM_24")
	json.dump(cue_sheet(sc, info), open(f"{a.out}/mega-primus-cues.json", "w"), indent=1)
	print(info, "samples", mix.shape[1], round(time.time() - t0, 1), "s")
