#include "game/ui/tileview/citymesh.h"

namespace OpenApoc::City3D
{
namespace
{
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
	// The open suspension walks of the industrial district.
	sp<Model> walks[2];
	for (int i : {0, 1})
		walks[i] = authored("catwalk-" + std::to_string(209 + i), {{"tile", stack({209 + i})}});
	std::map<int, sp<Model>> stations, tracks;
	std::map<std::string, sp<Model>> posts;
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
			const int below = tile(p - 10000);
			const bool foot = below == 900 || below == 118;
			const std::string kind = !above && track(tile(p + 20000)) ? "gap"
			                         : below == 15                    ? "extended"
			                         : above >= 91 && above <= 93     ? "stacked"
			                                                          : "plain";
			auto &m = posts[kind + (foot ? "-foot" : "")];
			if (!m)
			{
				m = authored("tube-post-" + kind);
				// Two of the parts that carry a post end short of its foot.
				if (foot)
					append(*m, *authored("tube-post-foot"));
			}
			place(m, p);
		}
	}
}
} // namespace OpenApoc::City3D
