#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
void Builder::modules()
{
	auto vent = authored("wall-straight-outer-top");
	Sheet views[] = {stack({132, 126, 122}), stack({133, 127, 123}), stack({131, 128, 124}),
	                 stack({130, 129, 125})};
	auto sample = [&](int k, int u, int v)
	{
		auto xy = views[k](u, v);
		return pixel(xy.x, xy.y);
	};
	// Roll the shell around the blades. Keep each course level across the seam.
	double levels[][2] = {{10, 16},   {21, 15.7}, {21.6, 15}, {22, 15.8}, {27, 15.2},
	                      {33.5, 14}, {34, 13.3}, {34.5, 14}, {38, 12.9}, {42, 11},
	                      {45, 8},    {47, 5},    {48, 0}};
	for (int j = 1; j < 13; j++)
	{
		auto [z, r] = levels[j - 1];
		auto [Z, R] = levels[j];
		auto shell = [](double a, double radius, double h)
		{ return Point{radius * cos(a), radius * sin(a), h}; };
		for (int i = -12; i < 12; i++)
		{
			double a = i * pi / 24, b = (i + 1) * pi / 24;
			Paint skin = [&](double, double y, double h)
			{
				double v = j < 3   ? 55
				           : j < 7 ? 43
				                   : clamp(69 - h, 21., 31.),
				       u = (j < 7 ? 32 : 35) - y * (j < 7 ? .73 : .54);
				return i < 0 ? views[1](std::min(u - 1, j < 3 ? 34. : 37.), v)
				             : views[0](std::max(u, j < 7 ? 21. : 24.), v);
			};
			vent->quad(shell(a, r, z), shell(b, r, z), shell(b, R, Z), shell(a, R, Z),
			           j == 2 || j == 6 ? 147 : skin);
		}
		for (int s : {-1, 1})
		{
			auto band = [&](double x, double w, double h) { return Point{x, s * w, h}; };
			int red[] = {39, 38, 36, 34};
			vent->quad(band(-8, r, z), band(0, r, z), band(0, R, Z), band(-8, R, Z),
			           s > 0   ? sample(0, 15, 42)
			           : j < 9 ? sample(1, 47, 42)
			                   : red[j - 9],
			           .87 + .16 * j / 13);
			vent->quad(band(-8, r, z), band(-8, r * .86, z), band(-8, R * .86, Z), band(-8, R, Z),
			           39);
			vent->quad(band(-8, r * .86, z), band(-5, r * .86, z), band(-5, R * .86, Z),
			           band(-8, R * .86, Z), 182);
		}
		vent->quad({-5, -r, z}, {-5, r, z}, {-5, R, Z}, {-5, -R, Z}, 87);
	}
	double widths[] = {13.6, 13.3, 12.8, 11.7, 10, 6.4};
	for (int i = 0; i < 5; i++)
	{
		double z = 16 + 5.9 * i, w = widths[i], W = widths[i + 1];
		vent->quad({-8, -w, z + 1}, {-8, w, z + 1}, {-5, W, z + 4.4}, {-5, -W, z + 4.4},
		           sample(3, 25, 34));
		vent->quad({-8, -w, z}, {-8, w, z}, {-8, w, z + 1}, {-8, -w, z + 1}, sample(2, 39, 36));
		vent->quad({-8, -w, z + 1}, {-8, w, z + 1}, {-7.5, w, z + 2}, {-7.5, -w, z + 2},
		           sample(3, 25, 37));
	}
	vent->quad({-16, -15, 13}, {-16, 15, 13}, {-8, 15, 16}, {-8, -15, 16}, 23);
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
					m->quad(
					    a, b, {b.x, b.y, 0}, {a.x, a.y, 0}, [&](double x, double y, double z)
					    { return tileUV(2, 32 + sign * (x - y), 32 + sign * (x + y) * .5 - z); });
			}
		}
		place(m, p);
	}
}
} // namespace OpenApoc::City3D
