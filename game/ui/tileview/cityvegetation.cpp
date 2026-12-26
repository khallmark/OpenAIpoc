#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
namespace
{
// The picture that a part has in the player's own data.
Pictures own(int t)
{
	return {{"tile", [t](double u, double v) { return tileUV(t, u, v); }}};
}

// The derelict shaft. The clean one is in city-street.glb, and the Space Port's in city-port.glb
// and city-terminal.glb.
void shaft(Model &m, int t, double radius)
{
	auto ring = [](double a, double r, double z) { return Point{r * cos(a), r * sin(a), z}; };
	auto corner = [&](double a, double z)
	{ return ring(a, 16 / std::max(std::abs(cos(a)), std::abs(sin(a))), z); };
	auto lining = [&](double x, double y, double z)
	{ return tileUV(t, 32 + (x - y) * 1.04, 8 + (16 - z) * .77); };
	auto stone = [&](double x, double y, double z)
	{ return tileUV(t, 32 + x - y, 32 + std::abs(x + y) / 2 - z); };
	Paint lip = [](double x, double y, double)
	{ return tileUV(171, 32 + x - y, 16 + (x + y) / 2); };
	for (int i = 0; i < 32; i++)
	{
		double a = i * pi / 16, b = (i + 1) * pi / 16;
		m.quad(corner(a, 0), corner(b, 0), corner(b, 16), corner(a, 16), stone);
		m.quad(corner(a, 16), corner(b, 16), ring(b, radius, 16), ring(a, radius, 16), lip);
		m.quad(ring(a, radius, 16), ring(b, radius, 16), ring(b, radius - .5, 15),
		       ring(a, radius - .5, 15), 145);
		m.quad(ring(a, radius - .5, 15), ring(b, radius - .5, 15), ring(b, radius - 1, 0),
		       ring(a, radius - 1, 0), lining);
		if (i % 2 == 0)
			m.quad({0, 0, .1}, ring(a, radius - 1, .1), ring(b, radius - 1, .1),
			       ring(b + pi / 16, radius - 1, .1), 87);
	}
}

void scaffold(Model &m)
{
	Sides metal{147, 145, 143, 144};
	for (int k = 0; k < 4; k++)
	{
		auto at = [&](double u, double v, double z) { return rotate(u, v, z, k); };
		auto p = turn(11, 11, k);
		m.frustum(p.x, p.y, .78, 0, p.x, p.y, .78, 16, metal, 144);
		for (int edge : {-11, 11})
		{
			auto a = turn(edge, 11, k), b = turn(0, 11, k);
			m.frustum(a.x, a.y, .32, 0, b.x, b.y, .32, 16, metal);
		}
		for (double v : {10.65, 11.35})
			m.quad(at(-11, v, 15.2), at(11, v, 15.2), at(11, v, 16), at(-11, v, 16), 145);
		m.quad(at(-11, 10.65, 16), at(11, 10.65, 16), at(11, 11.35, 16), at(-11, 11.35, 16), 144);
	}
}
} // namespace

void Builder::vegetation()
{
	// The paint of city-plants.glb: the four park floors and the crowns, side by side.
	const auto plants = sheet(160, 240);
	const Pictures pictures{
	    {"plants", [&](double u, double v) { return UV{plants.x + u, plants.y + v}; }}};
	// The crowns of relatively unobstructed trees in the art. The GLB counts on their order.
	// The gardens have other trees than the groves.
	constexpr struct
	{
		int t, u, v, w, h;
	} crowns[] = {
	    {100, 31, 6, 6, 14}, {102, 5, 20, 5, 10},  {101, 6, 16, 5, 11}, {108, 30, 11, 6, 8},
	    {106, 13, 24, 3, 5}, {101, 32, 8, 3, 8},   {102, 35, 27, 5, 9}, {106, 6, 25, 7, 7},
	    {103, 38, 31, 9, 8}, {107, 8, 17, 14, 16}, {104, 41, 0, 8, 21}, {94, 17, 14, 7, 9},
	    {94, 21, 28, 7, 10}, {94, 22, 12, 8, 9},   {94, 29, 28, 8, 9},  {94, 33, 8, 6, 8},
	    {94, 41, 10, 7, 9},  {94, 44, 24, 7, 10},  {94, 49, 18, 9, 12}, {95, 12, 31, 5, 4},
	    {95, 14, 11, 8, 13}, {95, 16, 33, 6, 5},   {95, 20, 20, 9, 17}, {95, 27, 11, 9, 10},
	    {95, 36, 11, 7, 8},  {95, 40, 24, 7, 5},   {95, 45, 26, 6, 4},  {95, 51, 22, 5, 13},
	    {95, 56, 15, 6, 14}, {96, 24, 23, 9, 11},  {96, 48, 28, 9, 7}};
	for (int slot = 0; slot < int(std::size(crowns)); slot++)
	{
		const auto [t, u, v, w, h] = crowns[slot];
		const int x = plants.x + 90 + slot % 4 * 20, y = plants.y + 4 + slot / 4 * 30;
		// No background, trunk or pond pixels on the far side of a crown.
		for (int j = -4; j < 26; j++)
			for (int i = -10; i < 10; i++)
			{
				const int c = sprite(t, u + clamp(i, -w / 2, w / 2), v + clamp(j, 0, h - 1));
				pixel(x + i, y + j) =
				    c == 47 || c == 50 || c == 107 || (c >= 109 && c <= 111) ? c : 110;
			}
	}
	// Inpaint the path and pond underneath the plants, never the original sprite.
	for (int t = 94; t < 98; t++)
	{
		const int left = plants.x + 8, top = plants.y + 4 + 60 * (t - 94);
		const auto surface = [](int c) {
			return c > 27 && c != 50 && c != 86 && c != 87 && (c < 102 || c > 111) && c != 145 &&
			       c != 147;
		};
		for (int v = 12; v < 53; v++)
			for (int u = 0; u < 65; u++)
			{
				int c = sprite(t, u, v);
				if (c != 108 || t == 97)
				{
					for (int d = 1; d <= 10 && !surface(c); d++)
					{
						c = sprite(t, u - d, v);
						if (!surface(c))
							c = sprite(t, u + d, v);
					}
					if (!surface(c))
					{
						c = sprite(2, u, v - 16);
						if (!c)
							c = 43;
					}
				}
				pixel(left + u, top + v) = c;
			}
	}
	// A tree that reaches into the storey above has a low form for under a road or a tube.
	const auto planting = [&](int t, bool covered)
	{
		const auto name = (t < 98 ? "park-" : "grove-") + std::to_string(t);
		auto shape = authored(name, pictures);
		if (const auto trees = name + (covered ? "-low" : "-tall"); hasAuthored(trees))
		{
			const auto more = authored(trees, pictures);
			shape->quads.insert(shape->quads.end(), more->quads.begin(), more->quads.end());
		}
		return shape;
	};
	std::map<int, sp<Model>> floors, shapes;
	auto floor = [&](int p)
	{
		int ground = tile(p - 10000);
		auto &m = floors[ground];
		if (!m)
		{
			m = mksp<Model>();
			m->quad({-16, -16, .04}, {16, -16, .04}, {16, 16, .04}, {-16, 16, .04},
			        [&](double x, double y, double)
			        { return tileUV(ground, 32 + (x - y) * .97, 16 + (x + y) * .48); });
		}
		place(m, p, 0, 0, 24, Part::Rebuilt);
	};
	// These buildings stand on pillars, taper or stop short of the edge of their tile, so the
	// ground below them shows. Keep the list the same as in vegetation.js.
	constexpr int open[][2] = {{140, 140}, {149, 157}, {163, 168}, {231, 239}, {275, 278},
	                           {284, 287}, {309, 313}, {333, 339}, {350, 368}, {389, 397},
	                           {454, 477}, {481, 516}, {609, 611}, {628, 634}, {657, 662},
	                           {677, 693}, {705, 706}, {717, 718}, {765, 781}, {817, 834},
	                           {885, 895}, {904, 908}, {914, 940}};
	for (int p = 0; p < 100000; p++)
	{
		int t = tile(p);
		// Lamps sit on the reconstructed road without replacing its surface.
		if (t >= 14 && t <= 51 && sprite(t, t % 2 ? 6 : 56, 13) == 185)
		{
			auto &m = shapes[t];
			if (!m)
				m = authored(t % 2 ? "lamp-odd" : "lamp-even", own(t));
			place(m, p, 0, 0, 24, Part::Rebuilt);
			continue;
		}
		if (p >= 10000 && p < 20000 && scene.parts[p] != Part::Original &&
		    std::any_of(std::begin(open), std::end(open),
		                [t](const int(&r)[2]) { return t >= r[0] && t <= r[1]; }) &&
		    occupied(tile(p - 10000), 15 * 1024))
			floor(p);
		if (!t || scene.parts[p] != Part::Original)
			continue;
		if (t == 13 || t == 177 || t == 211)
		{
			const bool port = t == 13 && aprons.count(apron(p));
			auto &m = shapes[port ? -1 : t];
			if (!m && port)
			{
				m = authored("port-shaft");
				append(*m, *authored("port-shaft-sides", own(t)));
			}
			else if (!m && t == 13)
				m = authored("shaft-13", own(t));
			if (!m)
			{
				m = mksp<Model>();
				if (t == 211)
					scaffold(*m);
				else
				{
					int rim = 0;
					while (rim < 32 && occupied(t, 16 * 32 + rim))
						rim++;
					shaft(*m, t, 16 - rim * .5);
				}
			}
			if (t == 211 && occupied(tile(p - 10000), 15 * 1024))
				floor(p);
			place(m, p, 0, 1, 24, Part::Rebuilt);
			continue;
		}
		if (t < 94 || t > 109)
			continue;
		const bool covered = tile(p + 10000);
		auto &m = shapes[t * 32 + covered];
		if (!m)
			m = planting(t, covered);
		place(m, p, 0, 1, 24, Part::Rebuilt);
		if (t > 97)
			floor(p);
	}
}
} // namespace OpenApoc::City3D
