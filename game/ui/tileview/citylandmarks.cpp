#include "game/ui/tileview/citymesh.h"

namespace OpenApoc::City3D
{
// Draw from the same indexed palette ranges as the browser. Keep this independent
// of the simulation RNG so opening the explorer never changes a game.
Sheet Builder::roofGrain()
{
	const int samples[][3] = {{229, 16, 18},   {398, 22, 25},   {378, 104, 107}, {247, 139, 142},
	                          {370, 150, 154}, {476, 240, 242}, {770, 64, 65},   {765, 80, 84}};
	auto s = sheet(192, 240);
	for (int i = 0; i < 8; i++)
	{
		auto [t, lo, hi] = samples[i];
		std::vector<uint8_t> colors;
		if (t < int(mesh.tiles.size()))
			for (auto c : mesh.tiles[t].sprite)
				if (c >= lo && c <= hi)
					colors.push_back(c);
		uint32_t seed = t;
		for (int y = 0; y < 60; y++)
			for (int x = 0; x < 96; x++)
			{
				seed = seed * 1664525u + 1013904223u;
				pixel(s.x + i % 2 * 96 + x, s.y + i / 2 * 60 + y) =
				    colors.empty() ? lo : colors[(seed >> 8) % colors.size()];
			}
	}
	return s;
}
namespace
{
Paint swatch(Sheet sheet, int i)
{
	return [=](double x, double y, double)
	{
		return sheet(i % 2 * 96 + 48 + clamp(x * .85, -44., 44.),
		             i / 2 * 60 + 30 + clamp(y * .53, -26., 26.));
	};
}
void extrusion(Model &m, double x, double X, const std::vector<UV> &profile,
               const std::vector<Paint> &skin, const Paint &end)
{
	double floor = profile.front().y;
	for (size_t i = 1; i < profile.size(); i++)
	{
		auto a = profile[i - 1], b = profile[i];
		m.quad({x, a}, {X, a}, {X, b}, {x, b}, skin.size() == 1 ? skin.front() : skin[i - 1]);
		if (a.x != b.x)
			for (double u : {x, X})
				m.quad({u, a.x, floor}, {u, b.x, floor}, {u, b}, {u, a}, end);
	}
}
void capsule(Model &m, int l, int r, double radius, const std::vector<double> &profile,
             const std::vector<Paint> &colors, const Paint &top)
{
	std::vector<UV> ring;
	for (int side : {-1, 1})
		for (int i = 0; i <= 12; i++)
		{
			double a = pi * i / 12;
			ring.emplace_back((side > 0 ? r : l) + side * radius * sin(a), -side * radius * cos(a));
		}
	for (size_t i = 0; i < ring.size(); i++)
	{
		auto a = ring[i], b = ring[(i + 1) % ring.size()];
		for (size_t j = 1; j < profile.size(); j++)
			m.quad({a, profile[j - 1]}, {b, profile[j - 1]}, {b, profile[j]}, {a, profile[j]},
			       colors[j - 1]);
		Point center{(l + r) * .5, 0, profile.back()};
		m.quad(center, {a, center.z}, {b, center.z}, center, top);
	}
}
void dish(Model &m, int t, const Paint &slate)
{
	m.frustum(0, 0, 16, 0, 0, 0, 16, 2, 147, slate);
	m.frustum(0, 0, 7, 2, 0, 0, 4, 7, {147, 27, 25, 146}, 26);
	auto p = [&](int i, double r)
	{
		double a = i * pi / 10, u = r * cos(a), h = r * r / 18;
		return rotate(u * .8 + h * .6, r * sin(a), 9 + h * .8 - u * .6, t == 497 ? 0 : 2);
	};
	for (int i = 0; i < 20; i++)
		for (int r : {0, 4})
			m.quad(p(i, r), p(i + 1, r), p(i + 1, r + 4), p(i, r + 4), i < 10 ? 19 : 26);
	m.frustum(0, 0, 1, 9, t == 497 ? 3 : -3, 0, .7, 14, 87, 19);
}
void starport(Model &m, const Rows &rows, Sheet text, const Paint &steel)
{
	extrusion(m, -94, 94, {{-31, 0}, {-31, 64}, {31, 64}, {31, 0}}, {27, 25, 147}, 27);
	m.quad({-15, 31.2, 0}, {15, 31.2, 0}, {15, 31.2, 24}, {-15, 31.2, 24}, 224);
	for (int x : {-9, -3, 3, 9})
		m.quad({x, 31.4, 0}, {x + 1, 31.4, 0}, {x + 1, 31.4, 23}, {x, 31.4, 23}, 226);
	for (int s : {-1, 1})
	{
		for (int x : {23, 33, 43, 53})
		{
			int a = s * (x - 3), b = s * (x + 3);
			m.quad({a, 31.2, 0}, {b, 31.2, 0}, {b, 31.2, 49}, {a, 31.2, 49}, 225);
		}
		for (int x : {65, 84})
			m.frustum(s * x, 22, 10, 0, s * x, 22, 10, 64, 27, 26);
		for (int z : {6, 10, 14, 46, 50, 54})
			m.frustum(s * 86, 24, 9, z, s * 86, 24, 9, z + 1, 24);
		int x = s * 112, top = rows[6][s < 0 ? 0 : 7] == 507 ? 112 : 80;
		m.frustum(x, -16, 13, 0, x, -16, 13, 64, {147, 27, 26, 147});
		m.frustum(x, -16, 13, 64, x, -16, 13, top, {147, 27, 26, 147}, 24);
		for (int k = 0; k < 4; k++)
		{
			auto p = [&](int u, int z) { return rotate(u, -13.2, z, k) + Point{x, -16, 0}; };
			m.quad(p(-5, top - 26), p(5, top - 26), p(11, top - 2), p(-11, top - 2),
			       k % 2 ? 11 : 8);
		}
		m.frustum(x, -16, 15, top - 2, x, -16, 16, top, 147, 25);
		for (int y : {-16, 16})
			m.quad({s * 94, y, 66}, {s * 94, y, 91}, {s * 120, y, 71}, {s * 120, y, 66}, 26);
	}
	extrusion(m, -96, 96, {{-32, 63}, {-32, 79}, {-28, 81}, {28, 81}, {32, 79}, {32, 63}},
	          {27, 24, steel, 24, 27}, 26);
	for (int s : {-1, 1})
	{
		m.quad({s * 96, 32, 64}, {s * 10, 32, 23}, {s * 10, 32, 72}, {s * 96, 32, 72}, 27);
		for (int z : {56, 60})
			m.quad({s * 70, 32.3, z}, {s * 10, 32.3, z}, {s * 10, 32.3, z + 3},
			       {s * 70, 32.3, z + 3}, z == 56 ? 73 : 69);
		m.frustum(65 * s, 0, 14, 81, 75 * s, 0, 3, 95, 25, 23);
	}
	m.frustum(0, 20, 13, 20, 0, 20, 13, 84, 27, steel);
	m.frustum(0, 20, 13.3, 54, 0, 20, 13.3, 60, 70, 68);
	for (int s : {-1, 1})
	{
		auto p = [&](int i, int r)
		{ return Point{s * r * cos(i * pi / 16), 33.2, 70 + r * sin(i * pi / 16)}; };
		for (int i = 0; i < 8; i++)
			m.quad(p(i, 3), p(i, 10), p(i + 1, 10), p(i + 1, 3), 71);
		m.quad({s * 3, 33.2, 64}, {s * 10, 33.2, 64}, {s * 10, 33.2, 70}, {s * 3, 33.2, 70}, 71);
	}
	capsule(m, -42, 42, 15, {81, 91, 94}, {27, 24}, steel);
	capsule(m, -51, 51, 19, {94, 97}, {27}, steel);
	Paint face = [&](double a, double, double h)
	{ return text(164 + a, 38 + a * .5 + (119 - h) * .92); };
	for (int x : {-38, 0, 38})
	{
		auto p = [&](int u, int y, int z) { return Point{x + u, y, 97 + z}; };
		for (int y : {-2, 2})
			m.quad(p(-10, y, 0), p(2, y, 0), p(10, y, 22), p(-10, y, 22), y > 0 ? face : 71);
		m.quad(p(-10, -2, 22), p(10, -2, 22), p(10, 2, 22), p(-10, 2, 22), 68);
		for (int u : {-10, 10})
			m.quad(p(u < 0 ? u : 2, -2, 0), p(u < 0 ? u : 2, 2, 0), p(u, 2, 22), p(u, -2, 22), 74);
	}
}
void apronWall(Model &m, int t, const Paint &steel)
{
	bool corner = t == 487 || t == 495, across = t == 488 || t == 496, east = t >= 492;
	auto path = [&](double s, double u, double z)
	{
		if (across)
			return Point{s, u, z};
		if (!corner)
			return Point{u - (t == 484 ? 16 : 0), s, z};
		double a = (s + 16) * pi / 64;
		return Point{(t == 487 ? 1 : -1) * (16 - (16 - u) * sin(a)), 16 - (16 - u) * cos(a), z};
	};
	auto panel = [&](double a, double b, double u, double z, double U, double Z, const Paint &color)
	{ m.quad(path(a, u, z), path(b, u, z), path(b, U, Z), path(a, U, Z), color); };
	int steps = corner ? 12 : 1;
	Paint wall = [&](double x, double, double z) { return steel.project(x, z, 0); };
	int blue[] = {11, 10, 9, 8, 7, 6, 7, 8, 9, 11}, gold[] = {74, 71, 68, 66, 67, 70, 72, 74};
	for (int i = 0; i < steps; i++)
	{
		double a = i * 32. / steps - 16, b = (i + 1) * 32. / steps - 16;
		for (int side : {-1, 1})
			panel(a, b, side * 7, 0, side * 7, 21, across ? wall : 87);
		for (int j = 0; j < 10; j++)
			panel(a, b, -8 * cos(j * pi / 10), 21 + 9 * sin(j * pi / 10),
			      -8 * cos((j + 1) * pi / 10), 21 + 9 * sin((j + 1) * pi / 10), blue[j]);
	}
	if (east && !across && !corner)
		for (int a : {-16, 0})
		{
			panel(a, a + 2, 7.2, 0, 7.2, 21, 74);
			for (int j = 0; j < 8; j++)
				panel(a, a + 2, -8.4 * cos(j * pi / 8), 21 + 9.5 * sin(j * pi / 8),
				      -8.4 * cos((j + 1) * pi / 8), 21 + 9.5 * sin((j + 1) * pi / 8), gold[j]);
		}
	if (t == 484 || t == 492)
		for (int l : {7, 19})
		{
			int r = l == 7 ? 19 : 27, radius = l == 7 ? 16 : 12;
			auto p = [&](int x, int j) {
				return Point{east ? -x : x - 16, radius * cos(j * pi / 12),
				             radius * sin(j * pi / 12)};
			};
			int colors[] = {72, 71, 70, 69, 68, 67, 66, 66, 67, 68, 69, 70};
			for (int j = 0; j < 12; j++)
			{
				m.quad(p(l, j), p(r, j), p(r, j + 1), p(l, j + 1), colors[j]);
				m.quad(p(r, j), p(r, j + 1), p(r, 0), p(r, 0), l == 7 ? 74 : 87);
			}
		}
}
void terraces(Model &m, const Paint &stone, const Paint &masonry)
{
	std::vector<UV> profile{{-46, 0}}, ribs{{-48, 0}};
	std::vector<Paint> paints;
	Paint base = [&](double x, double, double z) { return masonry.project(x, z, 0); };
	for (int i = 0; i < 4; i++)
	{
		int y = -46 + 10 * i, z = 34 + 16 * i;
		profile.insert(profile.end(), {{y, z},
		                               {y, z + 6},
		                               {y + 1, z + 9},
		                               {y + 3, z + 11},
		                               {y + 5, z + 12},
		                               {y + 10, z + 12}});
		paints.insert(paints.end(), {i ? 79 : base, 9, 8, 7, 6, stone});
		ribs.insert(ribs.end(), {{-48 + i * 10, 48 + i * 16}, {-38 + i * 10, 48 + i * 16}});
	}
	for (auto line : {&profile, &ribs})
		for (int j = int(line->size()) - 1; j >= 0; j--)
			line->emplace_back(-(*line)[j].x, (*line)[j].y);
	std::vector<Paint> back(paints.rbegin(), paints.rend());
	paints.push_back(stone);
	paints.insert(paints.end(), back.begin(), back.end());
	extrusion(m, -47, 31, profile, paints, 85);
	for (int x = -48; x <= 28; x += 19)
		extrusion(m, x, x + 4, ribs, {stone}, 83);
}
void senate(Model &m, const Paint &stone, const Paint &masonry)
{
	Paint top = [&](double x, double y, double) { return stone.project(x * .6, y * .42, 0); };
	Paint side = [&](double x, double y, double h) { return masonry.project(x - y, h - 32, 0); };
	auto drum = [&](int x, int rx, int ry, int z, int Z, int color, bool cap)
	{
		auto p = [&](int i, int h)
		{ return Point{x + rx * cos(i * pi / 24), ry * sin(i * pi / 24), h}; };
		for (int i = 0; i < 48; i++)
		{
			Paint wall = color;
			if (z == 0)
				wall = i % 2 ? 85 : 84;
			if (z == 16)
				wall = i < 6 || i >= 42 ? i % 2 ? 227 : 77 : side;
			m.quad(p(i, z), p(i + 1, z), p(i + 1, Z), p(i, Z), wall);
			if (cap)
				m.quad({x, 0, Z}, p(i, Z), p(i + 1, Z), {x, 0, Z}, top);
		}
	};
	drum(-23, 68, 74, 0, 14, 84, false);
	drum(-23, 70, 76, 14, 16, 80, true);
	for (int s : {-1, 1})
	{
		auto p = [&](double i, double r, int z)
		{ return Point{80 - r * cos(i * pi / 32), s * (28 + r * sin(i * pi / 32)), z}; };
		for (int i = 0; i < 16; i++)
		{
			for (int r : {52, 82})
			{
				m.quad(p(i, r, 0), p(i + 1, r, 0), p(i + 1, r, 21), p(i, r, 21), i % 2 ? 84 : 85);
				auto glass = [&](double j, int z) { return p(j, r + (r == 52 ? -.25 : .25), z); };
				for (int z : {4, 12})
					m.quad(glass(i + .2, z), glass(i + .8, z), glass(i + .8, z + 4),
					       glass(i + .2, z + 4), 229);
			}
			m.quad(p(i, 52, 21), p(i, 82, 21), p(i + 1, 82, 21), p(i + 1, 52, 21), top);
		}
		for (int i : {0, 16})
			m.quad(p(i, 52, 0), p(i, 82, 0), p(i, 82, 21), p(i, 52, 21), 85);
		for (int y = 81; y <= 106; y += 5)
			for (int z : {4, 12})
				m.quad({80.2, s * y, z}, {80.2, s * (y + 3), z}, {80.2, s * (y + 3), z + 4},
				       {80.2, s * y, z + 4}, 229);
	}
	for (int s : {-1, 1})
		for (int i = 0; i < 4; i++)
		{
			int y = s * (29 - 4 * i), z = 26 + 10 * i;
			m.frustum(5, y, 5, 16, 5, y, 5, z, {147, 27, 146, 147}, 23);
		}
	drum(22, 23, 21, 16, 56, 78, false);
	drum(22, 24, 22, 56, 58, 78, true);
	drum(22, 16, 15, 58, 62, 133, false);
	drum(22, 17, 16, 62, 64, 81, true);
	auto dome = [](int i, int j)
	{
		double a = i * pi / 12, b = j * pi / 10, r = 9 * cos(b);
		return Point{22 + r * cos(a), r * sin(a), 64 + 8 * sin(b)};
	};
	int colors[] = {27, 25, 22, 19, 17};
	for (int i = 0; i < 24; i++)
		for (int j = 0; j < 5; j++)
			m.quad(dome(i, j), dome(i + 1, j), dome(i + 1, j + 1), dome(i, j + 1), colors[j]);
	for (int s : {-1, 1})
	{
		int y = 15 * s;
		m.frustum(56, y, 4, 0, 56, y, 4, 14, 84, stone);
		m.quad({49, 11 * s, 14}, {60, 11 * s, 14}, {60, 24 * s, 22}, {49, 24 * s, 22}, stone);
	}
	for (int y : {-9, 9})
		m.frustum(22, y, 1.4, 64, 22, y, .65, 80, {26, 27, 24, 25}, 21);
}
void storefront(Model &m, int t)
{
	int h = t < 137 ? 8 : 16;
	m.frustum(0, 0, 13, 0, 0, 0, 13, h, {11, 11, 7, 7});
	if (t < 137)
	{
		m.frustum(0, 0, 14, 8, 0, 0, 16, 10, {122, 122, 119, 119});
		m.frustum(0, 0, 16, 10, 0, 0, 16, 16, {146, 75, 72, 146}, 86);
	}
	else
		m.frustum(0, 0, 14, 0, 0, 0, 14, 2, {27, 27, 24, 24}, 23);
	for (int k = 0; k < 4; k++)
	{
		auto c = turn(14, 14, k);
		m.frustum(c.x, c.y, 2, 0, c.x, c.y, 2, h, {27, 27, 25, 25});
		auto p = [&](double u, int z) { return rotate(u, -13.1, z, k); };
		for (int u : {-9, -3, 3, 9})
			m.quad(p(u - .6, 0), p(u + .6, 0), p(u + .6, h), p(u - .6, h), k == 2 ? 173 : 122);
	}
}
void sunBeds(Model &m, const Paint &bed)
{
	extrusion(m, -48, 48,
	          {{-48, 0}, {-48, 16}, {-22, 16}, {-20, 15}, {-8, 15}, {-5, 8}, {48, 8}, {48, 0}},
	          {75, bed, 140, bed, 73, bed, 141},
	          [&](double, double y, double z) { return bed.project(y, z, 0); });
	for (int x : {-16, 16})
		m.quad({x - 1, -5, 8.1}, {x + 1, -5, 8.1}, {x + 1, 41, 8.1}, {x - 1, 41, 8.1}, 74);
	for (int y : {-4, 20, 41})
		m.quad({-47, y, 8.1}, {47, y, 8.1}, {47, y + 1, 8.1}, {-47, y + 1, 8.1}, 73);
	auto copper = tilePaint(247);
	for (int x : {-32, 0, 32})
		for (int y : {8, 32})
		{
			auto p = [&](int i, int j)
			{
				double a = i * pi / 8, b = j * pi / 10, r = 9 * cos(b);
				return Point{x + r * cos(a), y + r * sin(a), 8 + 7 * sin(b)};
			};
			Paint paint = [&](double u, double v, double z)
			{ return copper.project((u - x) * .61 - 1, (v - y) * .61 + 2, 6 + (z - 8) * .82); };
			for (int i = 0; i < 16; i++)
				for (int j = 0; j < 5; j++)
					m.quad(p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1), paint);
		}
	std::vector<UV> roof{{-32, 15}, {-32, 21}, {-30, 25}, {-26, 28},
	                     {-22, 28}, {-18, 25}, {-16, 21}, {-16, 15}};
	extrusion(m, -38, 38, roof, {228, 226, 225, 224, 225, 226, 68}, 68);
	for (auto &v : roof)
		v.y += .35;
	for (double x = -38; x < 38; x += 7.5)
		extrusion(m, x, x + 1, roof, {68}, 69);
	for (int x : {-41, 41})
		m.frustum(x, -30, 5, 16, x, -30, 3, 26, {74, 73, 68, 69}, 67);
}
void works(Model &m, const Paint &steel)
{
	capsule(m, -32, 8, 15, {80, 86, 91, 95, 98}, {27, 11, 10, 25}, steel);
	extrusion(m, -47, 46, {{-14, 69}, {-14, 78}, {-8, 80}, {8, 80}, {14, 78}, {14, 69}},
	          {27, 25, steel, 25, 27}, 26);
	m.frustum(-32, 0, 14, 0, -32, 0, 12, 69, {147, 26, 27, 146}, steel);
	m.frustum(3, 0, 12, 0, 3, 0, 10, 30, {146, 26, 27, 146}, steel);
	m.frustum(0, 0, 6, 30, 0, 0, 6, 69, {27, 228, 225, 26});
	for (int y : {-8, 8})
	{
		m.frustum(10, y, 3, 24, 19, y, 3, 38, {75, 73, 68, 69});
		m.frustum(19, y, 3, 38, 39, y, 3, 69, {229, 228, 225, 226});
	}
	for (int z : {42, 52, 62})
		m.frustum(-32, 0, 13, z, -32, 0, 14, z + 4, {108, 106, 104, 107}, 105);
	// Sweep the pipe around each elbow, keeping the highlight continuous.
	const double path[][3] = {{-43, 18, 0},     {-43, 26, 0},  {-41, 30, .75}, {-37, 32, pi / 2},
	                          {-1, 32, pi / 2}, {3, 30, 2.39}, {5, 26, pi},    {5, 18, pi}};
	auto p = [&](int i, int j)
	{
		auto [x, z, a] = path[i];
		double b = j * pi / 6;
		return Point{x - 3 * cos(a) * cos(b), -5 + 3 * sin(b), 80 + z + 3 * sin(a) * cos(b)};
	};
	int colors[] = {55, 105, 106, 107, 108, 109, 110, 109, 108, 107, 106, 104};
	for (int i = 1; i < 8; i++)
		for (int j = 0; j < 12; j++)
			m.quad(p(i - 1, j), p(i, j), p(i, j + 1), p(i - 1, j + 1), colors[j]);
	for (int x : {-43, 5})
		m.frustum(x, -5, 4, 98, x, -5, 4, 100, 146, 27);
}
void redBays(Model &m, const Paint &steel)
{
	extrusion(m, -48, 1, {{-32, 0}, {-32, 32}, {32, 32}, {32, 0}}, {26}, 27);
	for (int y : {-16, 16})
		m.quad({1.1, y - 12, 4}, {1.1, y + 12, 4}, {1.1, y + 12, 30}, {1.1, y - 12, 30}, 147);
	for (int y : {-32, 0, 32})
	{
		extrusion(m, 0, 40, {{y - 2, 0}, {y - 2, 32}, {y + 2, 32}, {y + 2, 0}}, {25, 24, steel},
		          26);
		extrusion(m, -14, 48, {{y - 6, 32}, {y - 6, 39}, {y + 6, 39}, {y + 6, 32}}, {183, 36, 181},
		          183);
		for (int d : {-4, 0, 4})
			m.quad({48.1, y + d - 1, 32}, {48.1, y + d + 1, 32}, {48.1, y + d + 1, 38},
			       {48.1, y + d - 1, 38}, 244);
	}
	extrusion(m, -17, -3, {{-38, 32}, {-38, 40}, {38, 40}, {38, 32}}, {183, 35, 181}, 183);
	extrusion(m, -48, -17, {{-32, 32}, {-32, 40}, {32, 40}, {32, 32}}, {182, 36, 181}, 183);
	extrusion(m, -39, -29, {{-19, 40}, {-13, 44}, {-6, 46}, {6, 46}, {13, 44}, {19, 40}}, {16}, 86);
}
void arboretum(Model &m, Sheet view, const Paint &green, const Paint &violet)
{
	auto end = [&](int x) -> Paint {
		return [=](double, double v, double h)
		{ return view(112 + x - v, 120 + (x + v) * .5 - h); };
	};
	for (int y : {-36, -12, 12, 36})
	{
		extrusion(m, -48, 48,
		          {{y - 12, 0},
		           {y - 12, 20},
		           {y - 8, 23},
		           {y, 24},
		           {y + 8, 23},
		           {y + 12, 20},
		           {y + 12, 0}},
		          {108, green, green, green, green, 108}, end(48));
		m.quad({-48, y - 12, 20}, {-48, y - 11, 21}, {48, y - 11, 21}, {48, y - 12, 20}, 97);
	}
	extrusion(m, -10, 10, {{-64, 0}, {-32, 35}, {-12, 36}, {12, 36}, {32, 35}, {64, 0}}, {violet},
	          156);
	extrusion(
	    m, -11, 11,
	    {{-12, 35}, {-12, 54}, {-10, 59}, {-6, 62}, {0, 63}, {6, 62}, {10, 59}, {12, 54}, {12, 35}},
	    {156, violet, 151, 149, 150, 151, violet, 155}, end(11));
}
} // namespace

void Builder::landmark(Model &m, const Rows &rows, int type, Sheet grain)
{
	const auto steel = swatch(grain, 1), slate = swatch(grain, 5);
	switch (type)
	{
		case 357:
			m.frustum(0, 0, 16, 0, 0, 0, 16, 32, {27, 27, 25, 25}, 87);
			break;
		case 478:
			m.frustum(0, -16, 16, 0, 0, -16, 16, 30, {87, 87, 146, 87}, slate);
			m.frustum(0, -16, 10, 30, 0, -16, 9, 32, 147, steel);
			extrusion(m, -2, 2,
			          {{-31, 0}, {-31, 35}, {-20, 42}, {-10, 46}, {-3, 46}, {3, 40}, {32, 0}},
			          {26, 22, 21, 21, 22, 23},
			          [&](double, double y, double z) { return slate.project(y, z, 0); });
			break;
		case 497:
		case 506:
			dish(m, type, slate);
			break;
		case 504:
		{
			auto &r = rows[6];
			starport(m, rows, composite({{r[2], r[3], r[4], r[5], r[10], r[11], r[12], r[13]}}, 4),
			         steel);
			break;
		}
		case 498:
		case 509:
		{
			int s = type == 498 ? 1 : -1;
			m.frustum(s * 14, 0, 14, 0, -s * 8, 0, 5, 12, 27, steel);
			break;
		}
		case 244:
			sunBeds(m, swatch(grain, 3));
			break;
		case 232:
			for (int x : {-32, 32})
				capsule(m, x, x, 15.9, {0, 12, 14, 16}, {188, 226, 20}, 20);
			capsule(m, -32, 32, 15.9, {16, 22, 24, 28}, {188, 226, 19}, 17);
			capsule(m, -32, 32, 16, {28, 29.5}, {187}, swatch(grain, 0));
			break;
		case 401:
			works(m, steel);
			break;
		case 319:
			redBays(m, steel);
			break;
		case 781:
			senate(m, swatch(grain, 6), swatch(grain, 7));
			break;
		case 719:
			terraces(m, swatch(grain, 6), swatch(grain, 7));
			break;
		case 362:
		{
			Rows padded;
			for (auto &r : rows)
				padded.push_back({r[0], r[1], r[2], 0, r[3], r[4], r[5], 0, r[6], r[7], r[8], 0,
				                  r[9], r[10], r[11], 0});
			arboretum(m, composite(padded, 4), swatch(grain, 2), swatch(grain, 4));
			break;
		}
		default:
			if (type < 140)
				storefront(m, type);
			else
				apronWall(m, type, steel);
	}
}
} // namespace OpenApoc::City3D
