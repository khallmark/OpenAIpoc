#include "game/ui/tileview/citymesh.h"

namespace OpenApoc::City3D
{
namespace
{
void post(Model &m, double r, double lo, double hi)
{
	int metal[] = {87, 189, 75, 69, 71, 18, 75, 73, 18, 19, 69, 74, 75, 87, 194, 87};
	auto point = [&](int i, double z)
	{ return Point{r * cos(i * pi / 8), r * sin(i * pi / 8), z}; };
	for (int i = 0; i < 16; i++)
		m.quad(point(i, lo), point(i + 1, lo), point(i + 1, hi), point(i, hi), metal[i]);
}

void catwalk(Model &m, Sheet deck, int k)
{
	double w = k ? 8 : 6;
	auto at = [&](double u, double v, double z) { return rotate(u, v, z, k); };
	m.quad(at(-16, -w, 3), at(16, -w, 3), at(16, w, 3), at(-16, w, 3),
	       [&](double x, double y, double) { return deck(32 + x - y, 29 + (x + y) / 2); });
	m.quad(at(-16, -w, 0), at(16, -w, 0), at(16, w, 0), at(-16, w, 0), 87);
	for (double v : {-w, w})
	{
		m.quad(at(-16, v, 0), at(16, v, 0), at(16, v, 3), at(-16, v, 3), k ? 147 : 195);
		for (double u : {-15.6, 15.6})
		{
			auto p = at(u, v, 0);
			m.frustum(p.x, p.y, .42, 0, p.x, p.y, .42, 11, {87, 147, 195, 86}, 195);
		}
		auto h = [](double u) { return 6 + 5 * u * u / 256; };
		for (int u = -16; u < 16; u += 4)
		{
			int a = u + 4;
			m.quad(at(u, v, h(u)), at(a, v, h(a)), at(a, v, h(a) - .6), at(u, v, h(u) - .6), 87);
			m.quad(at(u, v - .32, h(u)), at(a, v - .32, h(a)), at(a, v + .32, h(a)),
			       at(u, v + .32, h(u)), k ? 147 : 195);
		}
	}
}

// The tubes, their junctions and the transfer towers are kits in city-tubes.glb. A tile still
// has one shape, put together from the parts of its own connections.
constexpr const char *sides[] = {"n", "e", "s", "w"};
sp<Model> junction(int ports)
{
	auto m = authored("tube-junction");
	for (int k = 0; k < 4; k++)
		append(*m,
		       *authored((ports & (1 << k) ? "tube-arm-" : "tube-sill-") + std::string(sides[k])));
	if (!(ports & 16))
		append(*m, *authored("tube-cap"));
	return m;
}

sp<Model> transfer(int code, Sheet skin)
{
	auto m = authored("tower", {{"tower", skin}});
	for (int i = 0; i < 12; i++)
		if (code & (1 << i))
			append(*m, *authored(std::string("tower-dock-") + sides[i % 4]), 0, 16 * (i / 4));
	return m;
}
} // namespace

void Builder::transit()
{
	// Original N/E/S/W/up/down sprite sockets, independent of game routing fixes.
	auto track = [](int t)
	{
		constexpr int ports[] = {5, 10, 48, 34, 33, 36, 40, 50, 49, 52, 56, 44, 35, 38, 41, 10};
		return t >= 72 && t <= 87 ? ports[t - 72] : 0;
	};
	auto incoming = [&](int p)
	{
		int mask = 0, step[] = {-100, 1, 100, -1};
		for (int k = 0; k < 4; k++)
			if (track(tile(p + step[k])) & (1 << ((k + 2) % 4)))
				mask |= 1 << k;
		return mask;
	};
	auto skin = stack({90, 89, 88});
	sp<Model> walks[] = {mksp<Model>(), mksp<Model>()};
	for (int i : {0, 1})
		catwalk(*walks[i], stack({209 + i}), i);
	std::map<int, sp<Model>> stations, tracks, posts;
	for (int p = 0; p < 100000; p++)
	{
		int t = tile(p), above = tile(p + 10000);
		if (t == 209 || t == 210)
			place(walks[t - 209], p);
		else if (t == 90 && above == 89 && tile(p + 20000) == 88)
		{
			int code = incoming(p) | (incoming(p + 10000) << 4) | (incoming(p + 20000) << 8);
			auto &m = stations[code];
			if (!m)
			{
				m = transfer(code, skin);
				clad(*m);
			}
			place(m, p, 0, 3);
		}
		else if (track(t))
		{
			int ports = track(t) | incoming(p);
			auto &m = tracks[ports];
			if (!m)
				m = ports == 5    ? authored("tube-ns")
				    : ports == 10 ? authored("tube-ew")
				    : ports == 48 ? authored("tube-lift")
				                  : junction(ports);
			place(m, p);
		}
		else if (t >= 91 && t <= 93)
		{
			bool gap = !above && track(tile(p + 20000)), extended = tile(p - 10000) == 15,
			     stacked = above >= 91 && above <= 93;
			auto &m = posts[4 * gap + 2 * extended + stacked];
			if (!m)
			{
				m = mksp<Model>();
				post(*m, 4.5, extended ? -14 : 0, gap ? 32.6 : stacked ? 16 : 16.6);
			}
			place(m, p);
		}
	}
}
} // namespace OpenApoc::City3D
