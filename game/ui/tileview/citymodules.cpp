#include "game/ui/tileview/citymesh.h"
#include <algorithm>
#include <iterator>

namespace OpenApoc::City3D
{
void Builder::modules()
{
	// The city wall is smooth steel, not mottled like the stone in the same greys. Read
	// down its side in the original: a dark lip, a white shine below the cap, then
	// ever darker to the foot. A row is a quarter of a level.
	constexpr int shine[] = {22, 22, 22, 21, 21,  20,  18,  17,  16,  16, 16, 16, 16, 16,
	                         16, 17, 18, 19, 20,  21,  21,  21,  22,  22, 22, 22, 22, 22,
	                         22, 23, 23, 23, 23,  23,  23,  24,  24,  24, 24, 24, 24, 25,
	                         25, 25, 25, 25, 25,  26,  26,  26,  26,  26, 27, 27, 27, 27,
	                         27, 27, 27, 27, 147, 147, 147, 147, 147, 147};
	constexpr int rows = std::size(shine);
	const auto sheen = sheet(16, rows + 12, 8);
	for (int y = 0; y < sheen.h; y++)
		for (int x = 0; x < sheen.w; x++)
			pixel(sheen.x + x, sheen.y + y) = shine[clamp(y - 6, 0, rows - 1)];
	const auto steel = [&](Model &model)
	{
		for (auto &q : model.quads)
		{
			double low = q.points[0].z;
			for (auto &p : q.points)
				low = std::min(low, double(p.z));
			// Leave the red line and the groove around it.
			if (q.index < 20 || q.index > 27 || (low > 13.4 && low < 13.9))
				continue;
			for (int i = 0; i < 4; i++)
				q.uv[i] = sheen(8, 6.5 + 4 * (14 - q.points[i].z));
			q.index = -1;
		}
	};
	// The rounded side faces +X. Its shell shows the two rear views of the original.
	auto vent = authored("wall-straight-outer-top");
	steel(*vent);
	append(*vent, *authored("wall-vent", {{"ventsouth", stack({132, 126, 122})},
	                                      {"ventnorth", stack({133, 127, 123})}}));
	clad(*vent);
	vent->wall = Model::Wall::Vent;
	std::map<int, sp<Model>> walls;
	int bases[] = {132, 133, 131, 130}, rotation[] = {2, 3, 1, 0};
	for (int p = 10000; p < 100000; p++)
	{
		int t = tile(p);
		if (t >= 122 && t <= 125 && tile(p - 10000) == 126 + t - 122 &&
		    tile(p - 20000) == bases[t - 122])
			place(vent, p - 20000, t - 122, 3);
		if (t < 110 || t > 121)
			continue;
		bool bend = t < 118, inside = t < 114, top = tile(p + 10000) < 110 || tile(p + 10000) > 133;
		auto &m = walls[4 * bend + 2 * inside + top];
		if (!m)
		{
			m = authored(std::string("wall-") + (bend ? "bent" : "straight") +
			             (inside ? "-inner" : "-outer") + (top ? "-top" : "-lower"));
			if (top)
				m->wall = bend ? Model::Wall::Bent : Model::Wall::Straight;
			steel(*m);
			clad(*m);
		}
		place(m, p, rotation[(t - 110) % 4]);
	}
	for (int p = 80000; p < 100000; p++)
		if (tile(p) == 573 && p % 100 > 0 && p % 100 < 99 && p / 100 % 100 > 0 &&
		    p / 100 % 100 < 99)
		{
			int base = p - 80000;
			Rows rows(9);
			for (int z = 0; z < 9; z++)
				for (int d : {-101, -100, -99, -1, 0, 1, 99, 100, 101})
					rows[z].push_back(tile(base + z * 10000 + d));
			if (std::any_of(rows[8].begin(), rows[8].end(),
			                [](int t) { return t < 565 || t > 573; }))
				continue;
			auto m = mksp<Model>();
			crossTower(*m, rows);
			clad(*m);
			place(m, base, 0, 0, 62);
			for (int z = 0; z < 9; z++)
				for (int j = -1; j <= 1; j++)
					for (int i = -1; i <= 1; i++)
					{
						int q = base + z * 10000 + 100 * j + i;
						if (z || tile(q) >= 359)
							scene.parts[q] = Part::Module;
					}
		}
	std::array<sp<Model>, 2> homes;
	for (int tall : {0, 1})
	{
		homes[tall] = house(tall);
		clad(*homes[tall]);
	}
	int recipes[][7] = {{908, 907, 906, 904, 908, 907, 896}, {908, 907, 948, 951, 951, 950, 896}};
	for (int p = 0; p < 40000; p++)
		if (tile(p) == 908)
		{
			int tall = tile(p + 20000) == 948, i = 0;
			while (i < 7 && tile(p + i * 10000) == recipes[tall][i])
				i++;
			if (i == 7)
				place(homes[tall], p, 0, 7);
		}
	roads();
	std::map<int, sp<Model>> slopes;
	for (int p = 0; p < 100000; p++)
	{
		int t = tile(p);
		if (t < 60 || t > 71)
			continue;
		auto &m = slopes[t];
		if (!m)
		{
			m = mksp<Model>();
			Point c[] = {{-16, -16, 0}, {16, -16, 0}, {16, 16, 0}, {-16, 16, 0}};
			for (auto &a : c)
				if (occupied(t, (a.x > 0 ? 31 : 0) + 32 * (a.y > 0 ? 31 : 0) + 15 * 1024))
					a.z = 16;
			auto grass = [](int axis)
			{
				return [=](double x, double y, double z)
				{
					if (!axis)
						x = 16 - 2 * z;
					else
						y = 16 - 2 * z;
					return tileUV(60 + axis, 32 + x - y, 32 + (x + y) * .5 - z);
				};
			};
			if (t >= 64)
			{
				int n = 0;
				while (n < 3 && c[n].z != (t < 68 ? 16 : 0))
					n++;
				auto b = c[(n + 1) % 4], d = c[(n + 2) % 4], e = c[(n + 3) % 4];
				m->quad(c[n], b, d, d, grass(n % 2));
				m->quad(c[n], d, e, e, grass(1 - n % 2));
			}
			else
				m->quad(c[0], c[1], c[2], c[3], grass(t % 2));
			for (int i = 0; i < 4; i++)
			{
				auto a = c[i], b = c[(i + 1) % 4];
				int sign = i == 0 || i == 3 ? -1 : 1;
				if (a.z || b.z)
					m->quad(a, b, {b.x, b.y, 0}, {a.x, a.y, 0},
					        [&](double x, double y, double z) {
						        return tileUV(2, 32 + sign * (x - y), 32 + sign * (x + y) * .5 - z);
					        });
			}
		}
		place(m, p);
	}
}
} // namespace OpenApoc::City3D
