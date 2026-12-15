#include "game/ui/tileview/citymesh.h"

namespace OpenApoc::City3D
{
namespace
{
// Clip ribs to the length of each chord, including the shorter inside edge of bends.
void girder(Model &m, Point a, Point b, double depth, double start = 0, double end = 8)
{
	auto point = [&](double u, double h) { return a + (b - a) * u - Point{0, 0, h}; };
	auto strip = [&](double l, double r, double top, double bottom, int color)
	{ m.quad(point(l, top), point(r, top), point(r, bottom), point(l, bottom), color); };
	strip(0, 1, 0, .5, 79);
	strip(0, 1, depth - .4, depth, 85);
	for (int i = int(start); i < end; i++)
	{
		auto u = [&](double f) { return clamp((i + f - start) / (end - start), 0., 1.); };
		double cuts[] = {0, .22, .36, 1};
		int colors[] = {78, 85, 83};
		for (int j = 0; j < 3; j++)
			if (u(cuts[j]) < u(cuts[j + 1]))
				strip(u(cuts[j]), u(cuts[j + 1]), .5, depth - .4, colors[j]);
	}
}

void bridge(Model &m, int t, Sheet road, Sheet trim)
{
	bool bend = t == 39, bank = t == 52, ramp = bank || t == 54 || t == 55,
	     vertical = t == 32 || t == 34 || t == 55;
	auto point = [&](double s, double w)
	{
		if (bend)
		{
			double a = (s + 16) * pi / 64;
			return Point{(16 + w) * cos(a) - 16, (16 + w) * sin(a) - 16, 2};
		}
		return Point{vertical ? w : s, vertical ? s : w, ramp ? 10 - s / 2 : 2};
	};
	if (bank)
	{
		m.quad({-16, -16, 16}, {16, -16, 0}, {16, 16, 0}, {-16, 16, 16}, tilePaint(60));
		auto side = [&](double x, double, double z)
		{ return trim(8 + 4 * (x + 16), 8 + 8 * (10 - x / 2 - z)); };
		for (int w : {-11, 11})
			m.quad({-16, w, 16}, {16, w, 0}, point(16, w), point(-16, w), side);
	}
	int steps = bend ? 24 : 4;
	for (int i = 0; i < steps; i++)
	{
		double s = 32. * i / steps - 16, S = 32. * (i + 1) / steps - 16;
		auto paint = [&](double x, double y, double)
		{
			double u =
			    bend ? 48 * atan2(y + 16, x + 16) / pi - 8 * (i / 8) : (vertical ? y : x) - s;
			double w = bend ? std::hypot(x + 16, y + 16) - 16 : vertical ? x : y;
			return road(8 + 4 * u, road.h * .5 + 4 * w);
		};
		auto lane = [&](int l, int r)
		{ m.quad(point(s, l), point(S, l), point(S, r), point(s, r), paint); };
		if (bend)
		{
			lane(-11, -2);
			lane(-2, 2);
			lane(2, 11);
		}
		else
			lane(-11, 11);
		if (bank)
			continue;
		Point depth{0, 0, 4};
		m.quad(point(s, -11) - depth, point(S, -11) - depth, point(S, 11) - depth,
		       point(s, 11) - depth, 86);
		for (int w : {-11, 11})
		{
			double ribs = bend ? std::round((16 + w) * pi / 8) : 8;
			girder(m, point(s, w), point(S, w), 4, ribs * i / steps, ribs * (i + 1) / steps);
		}
	}
}

void approach(Model &m, int t, Sheet tee, Sheet road)
{
	if (t >= 43 && t <= 47)
	{
		Paint paint = [&](double x, double y, double)
		{
			auto p = turn(x, y, t - 43);
			return tee(8 + 4 * (p.x + 16), tee.h * .5 + 4 * p.y);
		};
		m.quad({-16, -16, 2}, {16, -16, 2}, {16, 16, 2}, {-16, 16, 2},
		       t == 47 ? tilePaint(30) : paint);
	}
	else
	{
		int vertical = t % 2;
		auto point = [&](double s, double w) { return vertical ? Point{w, s, 2} : Point{s, w, 2}; };
		for (int l : {-16, 4})
			m.quad(point(-16, l), point(16, l), point(16, l + 12), point(-16, l + 12),
			       tilePaint(14 + vertical));
		for (int s = -16; s < 16; s += 8)
			m.quad(point(s, -4), point(s + 8, -4), point(s + 8, 4), point(s, 4),
			       [&](double x, double y, double)
			       {
				       double along = vertical ? y : x, across = vertical ? x : y,
				              offset = t == 19 ? 1 : (16 + (t < 50 ? -along : along)) / 32;
				       return road(8 + 4 * (along - s), road.h * .5 + 4 * (across - offset));
			       });
	}
	for (int k = 0; k < 4; k++)
		girder(m, rotate(-16, -16, 2, k), rotate(16, -16, 2, k), 2);
	if (t == 19)
		for (int x : {-12, 12})
			for (int y : {-9, 9})
				m.frustum(x, y, 1.8, 2, x, y, 1.8, 14, {84, 85, 81, 79});
}
} // namespace

void Builder::roads()
{
	// Re-ink the lane markings in road coordinates over a clean strip of asphalt.
	auto pavement = [&](bool tee)
	{
		auto s = sheet(tee ? 144 : 48, tee ? 144 : 104);
		for (int j = 0; j < s.h; j++)
			for (int i = 0; i < s.w; i++)
			{
				double x = (i + .5 - 8) / 4, y = (j + .5 - s.h / 2) / 4, a = fmod(x * 2 + 8, 8) - 4,
				       b = fmod(y * 2 + 40, 4) - 7;
				int c = sprite(14, floor(32 + a - b), floor(30 + (a + b) / 2));
				double d = std::abs(x - 16);
				if (std::abs(y) < 1 && std::abs(fmod(x + 8, 8) - 4) < 3)
					c = 139;
				else if (!tee)
				{
					if (std::abs(y) >= 10.25)
						c = 26;
				}
				else if ((y > -15 && y < -12 && d < 1) ||
				         (std::abs(y + 10) < .75 && d < 10 && std::abs(fmod(x + 2, 4) - 2) < 1))
					c = 139;
				else if (y > 10.25 || (y < -10.25 && d > 10.25))
					c = std::abs(y) < 11 || (y < 0 && d < 11) ? 26 : 22;
				pixel(s.x + i, s.y + j) = c;
			}
		return s;
	};
	auto road = pavement(false), tee = pavement(true), trim = sheet(144, 32);
	for (int j = 0; j < 32; j++)
		for (int i = 0; i < 144; i++)
		{
			int u = 4 + clamp((i - 8) / 4, 0, 31);
			pixel(trim.x + i, trim.y + j) = sprite(52, u, u + 7 + clamp((j - 8) / 4, 0, 3));
		}
	std::map<int, sp<Model>> models;
	for (int p = 0; p < 100000; p++)
	{
		int t = tile(p), k = 0;
		if (t == 40 || t == 41)
		{
			k = t == 40 ? 2 : 1;
			t = 39;
		}
		if (t == 939 || t == 940)
		{
			k = 2;
			t = 1877 - t;
		}
		bool deck = t == 31 || t == 32 || t == 34 || t == 39 || t == 52 || t == 54 || t == 55;
		if (!deck && t != 19 && (t < 43 || t > 51) && t != 937 && t != 938)
			continue;
		auto &m = models[t];
		if (!m)
		{
			m = mksp<Model>();
			if (deck)
				bridge(*m, t, road, trim);
			else if (t < 937)
				approach(*m, t, tee, road);
			else
			{
				auto point = [&](int s, int w, int z)
				{ return t == 938 ? Point{w, s, z} : Point{s, w, z}; };
				m->quad(point(-16, -16, 18), point(16, -16, 2), point(16, 16, 2),
				        point(-16, 16, 18), [&](double x, double y, double z)
				        { return tileUV(t, 32 + x - y, 34 + (x + y) / 2 - z); });
				for (int w : {-16, 16})
					m->quad(point(-16, w, 0), point(16, w, 0), point(16, w, 2), point(-16, w, 18),
					        26);
			}
		}
		place(m, p, k);
	}
}
} // namespace OpenApoc::City3D
