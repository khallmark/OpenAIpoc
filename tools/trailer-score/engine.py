"""Synthesis engine for the OpenApoc New Year trailer score.

Every sound is computed here from oscillators, noise and filters. No samples.
"""
import zlib
from functools import lru_cache

import numpy as np
from numba import njit
from scipy.signal import butter, oaconvolve, resample_poly, sosfilt, sosfiltfilt

SR = 48000
TAU = 2 * np.pi


def rng(*key):
	"""Deterministic noise per key, so a re-render is identical."""
	return np.random.default_rng(zlib.crc32(repr(key).encode()))


NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def m(name):
	"""'Bb4' -> MIDI number."""
	k = NOTE[name[0]]
	i = 1
	while name[i] in "#b":
		k += 1 if name[i] == "#" else -1
		i += 1
	return k + 12 * (int(name[i:]) + 1)


def hz(n):
	return 440.0 * 2 ** ((n - 69) / 12)


def db(x):
	return 10 ** (x / 20)


# ---------------------------------------------------------------- DSP kernels
@njit(cache=True, fastmath=True)
def saw(f, ph):
	out = np.empty(len(f))
	for i in range(len(f)):
		dt = f[i] / 48000.0
		v = 2 * ph - 1
		if ph < dt:
			t = ph / dt
			v -= t + t - t * t - 1
		elif ph > 1 - dt:
			t = (ph - 1) / dt
			v -= t * t + t + t + 1
		out[i] = v
		ph += dt
		if ph >= 1:
			ph -= 1
	return out


@njit(cache=True, fastmath=True)
def svf(x, fc, q, mode):
	"""Zero-delay state variable filter. mode 0 low, 1 band, 2 high."""
	out = np.empty(len(x))
	a = b = 0.0
	k = 1.0 / q
	for i in range(len(x)):
		c = min(max(fc[i], 15.0), 21000.0)
		g = np.tan(np.pi * c / 48000.0)
		a1 = 1.0 / (1.0 + g * (g + k))
		v3 = x[i] - b
		v1 = a1 * a + g * a1 * v3
		v2 = b + g * v1
		a = 2 * v1 - a
		b = 2 * v2 - b
		out[i] = v2 if mode == 0 else (v1 * k if mode == 1 else x[i] - k * v1 - v2)
	return out


@njit(cache=True, fastmath=True)
def acid_filter(x, fc, res, drive):
	"""Four-pole ladder with saturation in the feedback path."""
	out = np.empty(len(x))
	s1 = s2 = s3 = s4 = 0.0
	for i in range(len(x)):
		for _ in range(2):
			g = 1 - np.exp(-TAU * min(fc[i], 16000.0) / 96000.0)
			u = np.tanh(drive * x[i] - res * s4)
			s1 += g * (u - s1)
			s2 += g * (s1 - s2)
			s3 += g * (s2 - s3)
			s4 += g * (s3 - s4)
		out[i] = s4
	return out


@njit(cache=True, fastmath=True)
def follower(x, att, rel):
	out = np.empty(len(x))
	e = 0.0
	for i in range(len(x)):
		c = att if x[i] > e else rel
		e += (x[i] - e) * c
		out[i] = e
	return out


@njit(cache=True)
def slide_min(x, w):
	"""Minimum over the next w samples."""
	n = len(x)
	out = np.empty(n)
	dq = np.empty(n, np.int64)
	h = t = 0
	for i in range(n - 1, -1, -1):
		while t > h and x[dq[t - 1]] >= x[i]:
			t -= 1
		dq[t] = i
		t += 1
		while dq[h] >= i + w:
			h += 1
		out[i] = x[dq[h]]
	return out


def lp(x, fc, q=0.707):
	fc = np.full(len(x), float(fc)) if np.isscalar(fc) else fc
	return svf(x, fc, q, 0)


def bp(x, fc, q=1.0):
	fc = np.full(len(x), float(fc)) if np.isscalar(fc) else fc
	return svf(x, fc, q, 1)


def hp(x, fc, q=0.707):
	fc = np.full(len(x), float(fc)) if np.isscalar(fc) else fc
	return svf(x, fc, q, 2)


def lp4(x, fc, q=0.9):
	return lp(lp(x, fc, q), fc, 0.6)


def hpf2(x, fc, order=2):
	return sosfilt(butter(order, fc, "high", fs=SR, output="sos"), x, axis=-1)


def lpf2(x, fc, order=2):
	return sosfilt(butter(order, fc, "low", fs=SR, output="sos"), x, axis=-1)


def shelf(x, fc, gain_db, high=True):
	"""Linear shelf made from a complementary split, so stems still sum."""
	low = sosfiltfilt(butter(1, fc, "low", fs=SR, output="sos"), x, axis=-1)
	return low + (x - low) * db(gain_db) if high else (x - low) + low * db(gain_db)


def bell_eq(x, f0, gain_db, q=1.0):
	A = db(gain_db / 2)
	w = TAU * f0 / SR
	al = np.sin(w) / (2 * q)
	a0 = 1 + al / A
	sos = np.array([[(1 + al * A) / a0, -2 * np.cos(w) / a0, (1 - al * A) / a0,
	                 1, -2 * np.cos(w) / a0, (1 - al / A) / a0]])
	return sosfilt(sos, x, axis=-1)


def drive(x, amt, up=4):
	"""Oversampled soft clip."""
	y = resample_poly(x, up, 1, axis=-1)
	y = np.tanh(y * amt) / np.tanh(amt)
	return resample_poly(y, 1, up, axis=-1)[..., : x.shape[-1]]


def ns(sec):
	return max(8, int(round(sec * SR)))


def tt(n):
	return np.arange(n) / SR


def adsr(n, a, d, s, r):
	"""n includes the release."""
	t = tt(n)
	hold = max(n / SR - r, 0.001)
	e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d / 3, 1e-4)))
	e = np.minimum(e, 1)
	at = np.interp(hold, t, e)
	rel = np.clip((t - hold) / r, 0, 1)
	return np.where(t < hold, e, at * (0.5 + 0.5 * np.cos(np.pi * rel)) ** 1.5)


def fade(x, a=0.002, b=0.01):
	n = x.shape[-1]
	i, j = min(ns(a), n // 2), min(ns(b), n // 2)
	x = x.copy()
	x[..., :i] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(i) / i)
	x[..., n - j:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(j) / j)
	return x


def pan(x, p):
	"""p in -1..1, equal power."""
	a = (p + 1) * np.pi / 4
	return np.stack([x * np.cos(a), x * np.sin(a)]) * 1.0


def norm(x, peak=1.0):
	return x * (peak / (np.max(np.abs(x)) + 1e-12))


def drift(n, key, rate=3.0, depth=1.0):
	"""Slow random curve around zero."""
	k = max(4, int(n / SR * rate) + 4)
	r = rng("drift", key).standard_normal(k)
	return depth * np.interp(np.arange(n), np.linspace(0, n, k), r)


# ---------------------------------------------------------------- tonal voices
def stack(note, n, voices, cents, key, vib=0.0, vibrate=5.2, scoop=0.0, width=1.0):
	"""Detuned saws spread across the stereo field."""
	t = tt(n)
	r = rng("stack", key, note)
	out = np.zeros((2, n))
	for v in range(voices):
		pos = (v / (voices - 1) * 2 - 1) if voices > 1 else 0
		c = pos * cents + drift(n, (key, note, v), 2, 1.5)
		if vib:
			c = c + vib * np.clip((t - 0.35) / 0.6, 0, 1) * np.sin(
			    TAU * vibrate * (1 + 0.05 * r.uniform(-1, 1)) * t + r.uniform(0, 6))
		if scoop:
			c = c - scoop * np.exp(-t / 0.045)
		s = saw(hz(note) * 2 ** (c / 1200), r.uniform())
		out += pan(s, width * (pos if v % 2 else -pos))
	return out / np.sqrt(voices)


@lru_cache(4096)
def brass(note, dur, vel=1.0, bright=1.0, rel=0.35):
	"""Big polysynth brass: slow-opening filter, pitch scoop, late vibrato."""
	n = ns(dur + rel)
	x = stack(note, n, 5, 11, "br", vib=9, scoop=55)
	x += 0.5 * stack(note - 12, n, 2, 6, "br2", vib=6, scoop=40)
	t = tt(n)
	f0 = hz(note)
	op = (1 - np.exp(-t / 0.07)) * (0.62 + 0.38 * np.exp(-t / 0.5)) + 0.18 * np.clip(t / dur, 0, 1)
	fc = f0 * 0.9 + (900 + 3.6 * f0) * bright * (0.35 + 0.65 * vel) * op
	x = np.stack([lp4(c, fc, 1.15) for c in x])
	return (x * adsr(n, 0.035, 0.7, 0.78, rel) * vel * 0.42).astype(np.float32)


@lru_cache(4096)
def strings(note, dur, vel=1.0, bright=1.0, att=0.25, rel=0.6):
	n = ns(dur + rel)
	x = stack(note, n, 7, 17, "st", vib=11, vibrate=5.6)
	fc = np.full(n, min(14000, 1300 + 3.0 * hz(note) * bright * (0.5 + 0.5 * vel)))
	x = np.stack([hp(lp(c, fc, 0.7), max(110, hz(note) * 0.7)) for c in x])
	x = np.stack([c + 0.25 * bp(c, 2700, 1.4) for c in x])
	return (x * adsr(n, att, 0.6, 0.9, rel) * vel * 0.36).astype(np.float32)


@lru_cache(8192)
def spic(note, vel=1.0, length=0.16):
	"""Short bowed ostinato note."""
	n = ns(length + 0.12)
	t = tt(n)
	x = stack(note, n, 4, 14, "sp", scoop=18)
	x += pan(rng("bow", note).standard_normal(n) * 0.5 * np.exp(-t / 0.018), 0)
	fc = 500 + (2200 + 3 * hz(note)) * vel * np.exp(-t / 0.07)
	x = np.stack([hp(lp(c, fc, 0.8), hz(note) * 0.75) for c in x])
	e = np.minimum(t / 0.006, 1) * np.exp(-t / (length * 0.55))
	return fade(x * e * vel * 0.6, 0.001, 0.03).astype(np.float32)


VOW = {
    "ah": [(730, 1.0, 7), (1090, .55, 9), (2440, .22, 13), (3400, .12, 14), (4500, .05, 14)],
    "oh": [(480, 1.0, 7), (820, .5, 9), (2500, .1, 13), (3300, .06, 14), (4500, .02, 14)],
    "oo": [(330, 1.0, 6), (700, .22, 9), (2350, .05, 13), (3200, .03, 14), (4500, .01, 14)],
}


@lru_cache(2048)
def choir(note, dur, vel=1.0, vow="ah", att=0.3, rel=0.8, singers=8):
	"""Formant-synthesised singers with individual vibrato and drift."""
	n = ns(dur + rel)
	t = tt(n)
	out = np.zeros((2, n))
	r = rng("ch", note, vow)
	for s in range(singers):
		c = (r.uniform(-14, 14) + drift(n, ("ch", note, s), 3, 5)
		     + r.uniform(12, 24) * np.clip(t / 0.7, 0, 1) * np.sin(TAU * r.uniform(4.6, 6.0) * t + r.uniform(0, 6)))
		f = hz(note) * 2 ** (c / 1200)
		src = lp(saw(f, r.uniform()), 3800) + 0.05 * r.standard_normal(n)
		sh = r.uniform(0.94, 1.07)
		y = 0.10 * lp(src, hz(note) * 1.4)
		for ff, g, q in VOW[vow]:
			y += g * bp(src, ff * sh, q) * 1.6
		out += pan(y * np.minimum(1, t / (att * r.uniform(0.7, 1.4))), r.uniform(-0.9, 0.9))
	return (out / np.sqrt(singers) * adsr(n, att * 0.5, 0.5, 0.95, rel) * vel).astype(np.float32)


@lru_cache(2048)
def bell(note, vel=1.0, dur=4.0, ratio=3.51, idx=2.2, tine=0.35):
	"""Two-operator-pair FM bell, the glassy side of 1990s synths."""
	n = ns(dur)
	t = tt(n)
	f = hz(note)
	out = np.zeros((2, n))
	for ch, dt in ((0, 0.9992), (1, 1.0008)):
		w = TAU * f * dt * t
		a = np.sin(w + idx * vel * np.exp(-t / 0.5) * np.sin(ratio * w)) * np.exp(-t / (dur * 0.22))
		b = tine * np.sin(2.0 * w + 0.9 * vel * np.exp(-t / 0.12) * np.sin(7.07 * w)) * np.exp(-t / (dur * 0.1))
		out[ch] = a + b
	return (fade(out, 0.002, 0.3) * vel * 0.5).astype(np.float32)


@lru_cache(1024)
def piano(note, vel=1.0, dur=6.0):
	"""Stiff-string additive piano, slightly out of tune with itself."""
	n = ns(dur)
	t = tt(n)
	f = hz(note)
	r = rng("pno", note)
	B = 0.00035 * 2 ** ((note - 48) / 16)
	out = np.zeros((2, n))
	for k in range(1, 40):
		fk = f * k * np.sqrt(1 + B * k * k)
		if fk > 9000:
			break
		g = np.sin(np.pi * k * 0.122) / k ** (1.55 - 0.45 * vel) if k > 1 else 0.45
		d = (5.5 * 2 ** (-(note - 48) / 22)) / (1 + 0.16 * k + (fk / 3800) ** 2)
		for s, c in ((-1, -1.6), (0, 0.2), (1, 1.9)):
			p = np.sin(TAU * fk * 2 ** (c / 1200) * t + r.uniform(0, 6)) * np.exp(-t / d)
			out += pan(p * g, 0.35 * s + 0.1 * np.sin(k))
	th = lp(r.standard_normal(n), 700) * np.exp(-t / 0.02) * 0.8
	return (fade(out + th, 0.003, 0.4) * vel * 0.32).astype(np.float32)


@lru_cache(8192)
def pluck(note, vel=1.0, cut=1.0, dec=0.16, res=2.2, pw=False):
	"""Analogue sequencer note."""
	n = ns(dec * 4 + 0.05)
	t = tt(n)
	f = np.full(n, hz(note))
	x = saw(f, 0.1) + 0.8 * saw(f * 1.006, 0.6)
	if pw:
		x = saw(f, 0.0) - saw(f * 1.0015, 0.28 + 0.0)
	fc = 160 + (500 + 5200 * cut) * (0.3 + 0.7 * vel) * np.exp(-t / (dec * 0.6))
	x = lp(lp(x, fc, res), fc * 1.4, 0.7)
	return fade(x * np.minimum(t / 0.002, 1) * np.exp(-t / dec) * vel * 0.5, 0.001, 0.03).astype(np.float32)


def line(notes, glide=0.05, vib=16, bright=1.0, key="ld", rel=0.4, wave="saw"):
	"""Mono lead with portamento. notes: (start s, dur s, midi, vel)."""
	end = max(a + d for a, d, *_ in notes) + rel
	n = ns(end)
	p = np.full(n, float(notes[0][2]))
	amp = np.zeros(n)
	for a, d, k, v in notes:
		i, j = ns(a), min(n, ns(a + d))
		p[i:] = k
		amp[i:j] = v
	g = np.exp(-1 / (glide * SR / 3))
	p = sosfilt([[1 - g, 0, 0, 1, -g, 0]], p - p[0]) + p[0]
	amp = follower(amp, 1 / (0.03 * SR), 1 / (rel / 3 * SR))
	t = tt(n)
	v = vib * (0.4 + 0.6 * np.clip(np.sin(t * 0.7), 0, 1)) * np.sin(TAU * 5.4 * t)
	f = 440 * 2 ** ((p - 69 + v / 100) / 12)
	out = np.zeros((2, n))
	for c, q in ((-9, -0.5), (0, 0.1), (8, 0.5)):
		ff = f * 2 ** (c / 1200)
		s = saw(ff, 0.3 + c / 50) if wave == "saw" else np.sin(TAU * np.cumsum(ff) / SR) * 1.3
		out += pan(s, q)
	fc = np.clip((600 + 4.2 * f) * bright * (0.4 + 0.6 * amp), 100, 15000)
	return np.stack([lp4(c, fc, 1.2) for c in out]) * amp * 0.3


@lru_cache(64)
def glass(notes, dur, seed=0):
	"""High shimmering cluster; each partial fades in and out by itself."""
	n = ns(dur)
	t = tt(n)
	r = rng("glass", notes, seed)
	out = np.zeros((2, n))
	for k in notes:
		for j in range(5):
			f = hz(k) * (1 + r.uniform(-0.004, 0.004)) * (1 if j < 4 else 2.01)
			a = np.clip(np.sin(TAU * r.uniform(0.05, 0.16) * t + r.uniform(0, 6)), 0, 1) ** 1.6
			out += pan(np.sin(TAU * f * t + r.uniform(0, 6)) * a, r.uniform(-1, 1))
	e = np.clip(t / (dur * 0.35), 0, 1) * np.clip((dur - t) / (dur * 0.25), 0, 1)
	return (out * e / np.sqrt(5 * len(notes)) * 0.4).astype(np.float32)


# ---------------------------------------------------------------- bass
@lru_cache(4096)
def reese(note, dur, vel=1.0, grit=1.0, phase=0.0):
	"""Detuned moving bass over a clean sine sub."""
	n = ns(dur + 0.04)
	t = tt(n)
	f = np.full(n, hz(note))
	out = np.zeros((2, n))
	r = rng("re", note)
	for c, p in ((-17, -0.8), (-6, 0.5), (0, 0), (7, -0.5), (18, 0.8)):
		out += pan(saw(f * 2 ** (c / 1200), r.uniform()), p * 0.8)
		out += 0.4 * pan(saw(2 * f * 2 ** (c * 0.6 / 1200), r.uniform()), -p)
	fc = 260 + 1500 * grit * (0.55 + 0.45 * np.sin(TAU * (1.2 * t + phase))) * (0.35 + 0.65 * np.exp(-t / 0.25))
	out = np.stack([lp(c, fc, 1.6) for c in out]) * 0.5
	out = drive(out, 2.6 * grit + 0.6)
	out = hpf2(out, 95)
	sub = drive(np.sin(TAU * hz(note) * t) * 0.9, 1.3, 2)
	e = adsr(n, 0.004, 0.4, 0.85, 0.035)
	return ((out * 0.34 + pan(sub, 0) * 0.85) * e * vel).astype(np.float32)


@lru_cache(4096)
def moog(note, dur, vel=1.0, cut=1.0):
	n = ns(dur + 0.06)
	t = tt(n)
	f = np.full(n, hz(note))
	x = saw(f, 0) + 0.7 * saw(f * 1.004, 0.4) + 0.9 * np.sin(TAU * f * t)
	x = acid_filter(x, 130 + 1500 * cut * np.exp(-t / 0.13), 1.2, 0.9)
	return pan(x * adsr(n, 0.003, 0.3, 0.6, 0.05) * vel * 0.9, 0).astype(np.float32)


@lru_cache(4096)
def acid(note, dur, vel=1.0, cut=0.5, slide_from=None):
	n = ns(dur + 0.03)
	t = tt(n)
	k = np.full(n, float(note))
	if slide_from is not None:
		k += (slide_from - note) * np.exp(-t / 0.025)
	x = saw(hz(k), 0.0)
	fc = 180 + 3800 * cut * (0.35 + vel * np.exp(-t / 0.09))
	x = np.tanh(2.2 * acid_filter(x, fc, 3.35, 1.3))
	return pan(x * adsr(n, 0.003, 0.2, 0.7, 0.025) * 0.5, 0).astype(np.float32)


# ---------------------------------------------------------------- drums
@lru_cache(256)
def kick(vel=1.0, tone=50, dec=0.24, click=1.0):
	n = ns(0.55)
	t = tt(n)
	f = tone + 125 * np.exp(-t / 0.022) + 330 * np.exp(-t / 0.0045)
	x = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-(t / dec) ** 1.4)
	x = drive(x * 1.2, 2.0)
	c = bp(rng("k").standard_normal(n), 3400, 0.8) * np.exp(-t / 0.004) * 0.7 * click
	return pan(fade(x + c, 0.0006, 0.05) * vel, 0).astype(np.float32) * 1.25


@lru_cache(512)
def snare(vel=1.0, tone=188, dec=0.13, crack=1.0, var=0):
	n = ns(0.5)
	t = tt(n)
	r = rng("sn", var)
	b = (np.sin(TAU * (tone * t + 1.6 * (1 - np.exp(-t / 0.012)))) * np.exp(-t / 0.075)
	     + 0.55 * np.sin(TAU * tone * 1.78 * t) * np.exp(-t / 0.045))
	z = r.standard_normal((2, n))
	z = np.stack([hp(lp(c, 9500), 1100) + 0.8 * bp(c, 2300, 0.9) for c in z])
	z *= 0.55 * np.exp(-t / dec) * (0.4 + 0.6 * vel) + 0.9 * crack * np.exp(-t / 0.007)
	x = drive(pan(b, 0) * 1.1 + z * 0.55, 1.7)
	return (fade(x, 0.0006, 0.1) * vel).astype(np.float32)


@lru_cache(512)
def hat(vel=1.0, dec=0.035, var=0, tone=1.0):
	n = ns(dec * 6 + 0.02)
	t = tt(n)
	r = rng("hat", var)
	x = np.zeros(n)
	for f in (3170, 4210, 5270, 6130, 7411, 8893):
		x += np.sign(np.sin(TAU * f * tone * (1 + 0.004 * var) * t + r.uniform(0, 6)))
	x = hpf2(x * 0.16 + r.standard_normal(n) * 0.55, 7200, 3)
	return (pan(fade(lp(x, 13500) * np.exp(-t / dec), 0.0008, 0.01), 0.25) * vel * 0.5).astype(np.float32)


@lru_cache(64)
def crash(vel=1.0, dur=3.2, var=0, lowcut=2200):
	n = ns(dur)
	t = tt(n)
	r = rng("cr", var)
	out = np.zeros((2, n))
	for ch in range(2):
		x = r.standard_normal(n) * 0.8
		for _ in range(46):
			f = r.uniform(1900, 11500)
			x += 0.24 * np.sin(TAU * f * t + r.uniform(0, 6)) * np.exp(-t / r.uniform(0.3, dur * 0.33))
		x = hpf2(lp(x, 4500 + 9000 * np.exp(-t / 0.5)), lowcut)
		out[ch] = x * (0.55 * np.exp(-t / 0.12) + 0.45 * np.exp(-t / (dur * 0.24)))
	return (fade(out, 0.001, 0.5) * vel * 0.4).astype(np.float32)


@lru_cache(256)
def taiko(vel=1.0, tone=62, dec=0.5, var=0):
	n = ns(dec * 3 + 0.2)
	t = tt(n)
	r = rng("tk", var, tone)
	x = np.zeros(n)
	for k, g, d in ((1, 1, 1), (1.59, .5, .5), (2.14, .32, .36), (2.65, .2, .25), (3.4, .12, .18)):
		f = tone * k * (1 + 0.55 * np.exp(-t / 0.018)) * (1 + 0.004 * r.standard_normal())
		x += g * np.sin(TAU * np.cumsum(f) / SR + r.uniform(0, .5)) * np.exp(-t / (dec * d))
	sk = bp(r.standard_normal(n), 900, 0.7) * np.exp(-t / 0.014) * 1.2
	sk += bp(r.standard_normal(n), 3200, 0.9) * np.exp(-t / 0.005) * vel
	x = drive((x + sk) * 0.8, 1.6)
	return (pan(fade(x, 0.0008, 0.1), 0) * vel).astype(np.float32)


@lru_cache(256)
def metal(vel=1.0, base=310, dur=1.4, var=0):
	"""Struck pipe or girder."""
	n = ns(dur)
	t = tt(n)
	r = rng("mt", var, base)
	out = np.zeros((2, n))
	for k in range(16):
		f = base * (1 + k * 0.83 + r.uniform(-0.25, 0.25)) * (1 + 0.03 * k)
		d = dur * 0.3 / (1 + 0.28 * k)
		out += pan(np.sin(TAU * f * t + r.uniform(0, 6)) * np.exp(-t / d) / (1 + 0.22 * k), r.uniform(-.8, .8))
	out += pan(bp(r.standard_normal(n), 4200, 0.7) * np.exp(-t / 0.005), 0) * 2
	return (fade(out, 0.0008, 0.2) * vel * 0.2).astype(np.float32)


# ---------------------------------------------------------------- effects
@lru_cache(64)
def boom(vel=1.0, lo=30, hi=95, dur=3.5, var=0):
	"""Deep impact: falling sine, rumble and debris."""
	n = ns(dur)
	t = tt(n)
	r = rng("bm", var)
	x = np.sin(TAU * np.cumsum(lo + (hi - lo) * np.exp(-t / 0.13)) / SR) * np.exp(-t / (dur * 0.22))
	x = drive(x * 1.1, 1.8)
	z = r.standard_normal((2, n))
	z = np.stack([lp(c, 160 + 5200 * np.exp(-t / 0.09)) for c in z]) * np.exp(-t / (dur * 0.12))
	return (fade(pan(x, 0) + z * 0.8, 0.001, 0.6) * vel * 0.8).astype(np.float32)


@lru_cache(64)
def braam(notes, dur, vel=1.0, var=0):
	"""Distorted low brass wall."""
	n = ns(dur + 0.7)
	t = tt(n)
	x = np.zeros((2, n))
	for k in notes:
		x += stack(k, n, 5, 15, ("bra", var), scoop=70, vib=4)
	fc = 170 + 2500 * vel * (1 - np.exp(-t / 0.035)) * (0.25 + 0.75 * np.exp(-t / (dur * 0.45)))
	x = np.stack([lp4(c, fc, 1.3) for c in x]) / np.sqrt(len(notes))
	x = drive(x * 0.9, 2.4)
	return (hpf2(x, 38) * adsr(n, 0.012, dur, 0.55, 0.7) * vel * 0.6).astype(np.float32)


def riser(dur, vel=1.0, lo=250, hi=9000, var=0, tone=None):
	"""Noise and pitch rise that stops dead at the end."""
	n = ns(dur)
	t = tt(n)
	u = t / dur
	z = rng("ri", var).standard_normal((2, n))
	fc = lo * (hi / lo) ** (u ** 1.3)
	x = np.stack([bp(c, fc, 1.3) for c in z]) * 1.3
	if tone:
		for c, p in ((-12, -.6), (0, 0), (12, .6)):
			k = tone + 12 * u ** 1.6 + c / 100
			x += pan(lp(saw(hz(k), 0.2), fc * 0.7), p) * 0.35
	x *= u ** 2.2 * (1 - 0.25 * (0.5 + 0.5 * np.cos(TAU * np.cumsum(3 + 13 * u ** 2) / SR)))
	return fade(x * vel * 0.6, 0.02, 0.012)


def reverse(x, dur):
	n = ns(dur)
	y = x[:, :n][:, ::-1]
	return fade(y, 0.05, 0.008)


def wind(dur, key=0, lo=180, hi=700):
	n = ns(dur)
	r = rng("wind", key)
	out = np.zeros((2, n))
	for ch in range(2):
		fc = lo * (hi / lo) ** np.clip(0.5 + drift(n, (key, ch), 0.35, 0.3), 0, 1)
		out[ch] = bp(r.standard_normal(n), fc, 1.8) * np.clip(0.6 + drift(n, (key, ch, 1), 0.5, 0.3), 0.1, 1.5)
	return out


# ---------------------------------------------------------------- space
@lru_cache(8)
def room_ir(rt, bright=1.0, pre=0.02, seed=1):
	"""Diffuse stereo reverb: noise decaying at a different rate per band."""
	n = ns(rt * 1.25 + pre)
	t = tt(n)
	r = rng("ir", seed)
	out = np.zeros((2, n))
	bands = [(90, 250, 1.05), (250, 700, 1.0), (700, 2000, .88), (2000, 5000, .62 * bright), (5000, 12000, .36 * bright)]
	for ch in range(2):
		for lo, hi, k in bands:
			z = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), r.standard_normal(n))
			out[ch] += z * 10 ** (-3 * t / (rt * k)) * (0.75 if lo < 200 else 1)
	out *= 1 - np.exp(-t / 0.018)
	p = ns(pre)
	out = np.concatenate([np.zeros((2, p)), out[:, : n - p]], axis=1)
	out = fade(out, 0.0002, rt * 0.3)
	return out / np.sqrt(np.sum(out ** 2) / 2)


def reverb(x, *ir):
	h = room_ir(*ir)
	return oaconvolve(x, h, axes=1)[:, : x.shape[1]]


def pingpong(x, sec, fb=0.45, taps=6):
	"""x mono sum feeds alternating darker repeats."""
	src = x.mean(0)
	out = np.zeros_like(x)
	d = ns(sec)
	for i in range(1, taps + 1):
		src = lpf2(hpf2(src, 220, 1), 5200, 1)
		if i * d >= len(src):
			break
		g = fb ** (i - 1)
		out[i % 2, i * d:] += g * src[: len(src) - i * d]
		out[1 - i % 2, i * d:] += 0.25 * g * src[: len(src) - i * d]
	return out


# ---------------------------------------------------------------- tempo
class Tempo:
	"""Sections of whole bars; each has a start and end tempo."""

	def __init__(self, sections):
		self.s = []
		t = 0.0
		bar = 0
		for d in sections:
			d = dict(d)
			d.setdefault("bpm_end", d["bpm"])
			d.setdefault("beats", 4)
			b = d["bars"] * d["beats"]
			d.update(start=t, first_bar=bar, n=b)
			t += self._sec(d, b)
			bar += d["bars"]
			d["end"] = t
			self.s.append(d)
		self.end = t
		self.by = {d["name"]: d for d in self.s}

	@staticmethod
	def _sec(d, b):
		a, z, n = d["bpm"], d["bpm_end"], d["n"] if "n" in d else d["bars"] * d["beats"]
		if abs(a - z) < 1e-9 or b < 0:
			return b * 60 / a
		k = (z - a) / n
		return 60 / k * np.log((a + k * b) / a)

	def at(self, name, bar, beat=0.0):
		d = self.by[name]
		b = bar * d["beats"] + beat
		if b > d["n"]:
			return d["end"] + (b - d["n"]) * 60 / d["bpm_end"]
		return d["start"] + self._sec(d, b)


# ---------------------------------------------------------------- mixer
STEMS = ("drums", "bass", "music", "effects")
HALL = (4.2, 1.0, 0.028, 1)
ROOM = (0.9, 1.3, 0.006, 2)
VAST = (8.0, 0.8, 0.045, 3)


class Mix:
	def __init__(self, dur):
		self.n = ns(dur)
		self.ch = {}
		self.cfg = {}
		self.hits = []
		self.ducks = []

	def track(self, name, stem, gain=0.0, hall=0.0, room=0.0, vast=0.0, delay=None, hpass=None,
	          sat=0.0, eq=(), duck=0.0, auto=None):
		self.cfg[name] = dict(stem=stem, gain=gain, hall=hall, room=room, vast=vast, delay=delay,
		                      hpass=hpass, sat=sat, eq=eq, duck=duck, auto=auto)

	def add(self, name, t, x, g=1.0, p=None):
		if name not in self.ch:
			self.ch[name] = np.zeros((2, self.n), np.float32)
		if x.ndim == 1:
			x = pan(x, p or 0.0)
		elif p:
			a = (p + 1) * np.pi / 4
			x = x * np.array([[np.cos(a)], [np.sin(a)]]) * 1.414
		i = int(round(t * SR))
		if i < 0:
			x, i = x[:, -i:], 0
		j = min(self.n, i + x.shape[1])
		if j > i:
			self.ch[name][:, i:j] += (x[:, : j - i] * g).astype(np.float32)

	def hit(self, t, kind, strength, note=""):
		self.hits.append(dict(time=round(float(t), 4), kind=kind, strength=strength, note=note))

	def duck(self, t, depth=1.0):
		self.ducks.append((t, depth))

	def _duck_curve(self):
		g = np.zeros(self.n)
		n = ns(0.24)
		sh = np.minimum(tt(n) / 0.004, 1) * np.exp(-np.maximum(tt(n) - 0.03, 0) / 0.06)
		for t, d in self.ducks:
			i = int(t * SR) - ns(0.004)
			if 0 <= i < self.n:
				j = min(self.n, i + n)
				g[i:j] = np.maximum(g[i:j], d * sh[: j - i])
		return g

	def render(self, verbose=False):
		stems = {s: np.zeros((2, self.n)) for s in STEMS}
		send = {(s, k): np.zeros((2, self.n)) for s in STEMS for k in ("hall", "room", "vast")}
		dc = self._duck_curve()
		for name, x in self.ch.items():
			c = self.cfg[name]
			x = x.astype(np.float64)
			if c["hpass"]:
				x = hpf2(x, c["hpass"])
			for f, g, q in c["eq"]:
				x = bell_eq(x, f, g, q)
			if c["sat"]:
				x = drive(x, c["sat"], 2)
			x = x * db(c["gain"])
			if c["auto"] is not None:
				ts, gs = zip(*c["auto"])
				x = x * db(np.interp(np.arange(self.n) / SR, ts, gs))
			if c["duck"]:
				x = x * (1 - c["duck"] * dc)
			if verbose:
				print(f"  {name:12s} peak {20*np.log10(np.abs(x).max()+1e-9):6.1f} rms {10*np.log10((x**2).mean()+1e-12):6.1f}")
			if c["delay"]:
				sec, fb, wet = c["delay"]
				y = pingpong(x, sec, fb) * wet
				x = x + y
			stems[c["stem"]] += x
			for k in ("hall", "room", "vast"):
				if c[k]:
					send[(c["stem"], k)] += x * c[k]
		for (s, k), x in send.items():
			if np.any(x):
				ir = {"hall": HALL, "room": ROOM, "vast": VAST}[k]
				stems[s] += reverb(hpf2(x, 110 if k != "room" else 60), *ir)
		return stems


# ---------------------------------------------------------------- mastering
def true_peak(x):
	return max(np.abs(resample_poly(c, 4, 1)).max() for c in np.atleast_2d(x))


def kweight(x):
	sos = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, 0.73248077421585],
	                [1.0, -2.0, 1.0, 1, -1.99004745483398, 0.99007225036621]])
	return sosfilt(sos, x, axis=-1)


def lufs(x):
	"""ITU-R BS.1770-4 integrated loudness."""
	p = (kweight(x) ** 2).sum(0)
	c = np.concatenate([[0], np.cumsum(p)])
	w, h = ns(0.4), ns(0.1)
	i = np.arange(0, len(p) - w, h)
	z = (c[i + w] - c[i]) / w
	z = z[-0.691 + 10 * np.log10(z + 1e-12) > -70]
	z = z[-0.691 + 10 * np.log10(z) > -0.691 + 10 * np.log10(z.mean()) - 10]
	return -0.691 + 10 * np.log10(z.mean())


def master(stems, target=-14.0, ceiling=-1.3, thresh=-15.0, ratio=1.8, end_fade=1.5, ride=None):
	"""Every step is a linear filter or a shared gain curve, so the four
	finished stems add up to the finished master."""
	st = {k: shelf(shelf(hpf2(v, 28), 5000, 2.5), 70, -1.5, False) for k, v in stems.items()}
	mix = sum(st.values())
	n = mix.shape[1]
	if ride is not None:
		ts, gs = zip(*ride)
		g0 = db(np.interp(np.arange(n) / SR, ts, gs))
	else:
		g0 = np.ones(n)
	# bus compressor, detector high-passed so the kick does not pump everything
	pre = db(target - lufs(mix * g0))
	det = np.abs(hpf2(mix * g0 * pre, 90)).max(0)
	e = follower(det, 1 / (0.018 * SR), 1 / (0.20 * SR))
	over = np.maximum(20 * np.log10(e + 1e-9) - thresh, 0)
	gc = db(-over * (1 - 1 / ratio)) * g0 * pre
	f = np.ones(n)
	k = ns(end_fade)
	f[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
	gc *= f
	mk = 1.0
	c = db(ceiling)
	look = ns(0.004)
	win = np.hanning(look + 2)[1:-1]
	win /= win.sum()
	for _ in range(6):
		y = mix * gc * mk
		up = np.abs(np.stack([resample_poly(ch, 4, 1) for ch in y])).max(0)
		pk = up[: 4 * n].reshape(-1, 4).max(1)
		pk = np.maximum(pk, np.maximum(np.roll(pk, 1), np.roll(pk, -1)))
		need = np.minimum(1, c / (pk + 1e-12))
		hold = slide_min(need, look)
		rel = 1 - follower(1 - hold, 1.0, 1 / (0.07 * SR))
		gl = np.convolve(np.concatenate([np.ones(look), np.minimum(rel, hold)]), win)[look : look + n]
		l = lufs(y * gl)
		if abs(l - target) < 0.03:
			break
		mk *= db(target - l)
	g = gc * mk * gl
	out = {k: v * g for k, v in st.items()}
	return out, mix * g, dict(limiter_max_db=float(20 * np.log10(gl.min())),
	                          comp_max_db=float(-over.max() * (1 - 1 / ratio)))
