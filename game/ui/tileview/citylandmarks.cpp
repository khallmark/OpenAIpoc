#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
void Builder::crossTower(Model &m, const Rows &rows)
{
	auto view = composite(rows, 3);
	auto front = [&](double x, double, double z) { return view(58 + x * .92, 210 + .46 * x - z); };
	auto right = [&](double, double y, double z) { return view(134 - y * .92, 210 + .46 * y - z); };
	Sides panels{[&](double x, double y, double z) { return front(-x, -y, z); }, right, front,
	             [&](double x, double y, double z) { return right(-x, -y, z); }};
	for (int k = 0; k < 4; k++)
	{
		auto edge = [&](double u, double v, double z) { return rotate(u, -v, z, k); };
		double profile[][2] = {{16, 37}, {43, 37}, {46, 38}, {58, 38},  {61, 36},  {87, 36},
		                       {89, 38}, {94, 38}, {96, 36}, {125, 36}, {127, 38}, {128, 38}};
		for (size_t j = 1; j < std::size(profile); j++)
		{
			auto [z, w] = profile[j - 1];
			auto [Z, W] = profile[j];
			m.quad(edge(-23, w, z), edge(23, w, z), edge(23, W, Z), edge(-23, W, Z), panels[k]);
		}
		m.quad(edge(-3, 0, 140), edge(3, 0, 140), edge(3, 38, 128.2), edge(-3, 38, 128.2), 33);
		for (int s : {-3, 3})
			m.quad(edge(s, 0, 128), edge(s, 0, 140), edge(s, 38, 128.2), edge(s, 38, 128), 39);
		auto beam = [&](double u, double v, double z)
		{ return edge((v + u) * sqrt(.5), (v - u) * sqrt(.5), z); };
		m.quad(beam(-3, 0, 140.3), beam(3, 0, 140.3), beam(3, 44, 140.3), beam(-3, 44, 140.3), 16);
		for (int s : {-3, 3})
			m.quad(beam(s, 0, 128), beam(s, 0, 140.3), beam(s, 44, 140.3), beam(s, 44, 128),
			       s > 0 ? 85 : 26);
	}
	m.frustum(0, 0, 34, 16, 0, 0, 34, 127, 110, 16);
	m.quad({-38, -38, 128}, {38, -38, 128}, {38, 38, 128}, {-38, 38, 128}, 17);
	UV outline[] = {{21, 21}, {39, 21}, {41, 24}, {41, 34}, {34, 41}, {24, 41}, {21, 39}};
	for (int k = 0; k < 4; k++)
	{
		auto point = [&](int j, double z)
		{
			auto p = outline[j % 7];
			return rotate(p.x, p.y, z, k);
		};
		Paint shaft = [&](double x, double y, double z)
		{
			auto p = turn(x, y, -k);
			return view(96 + (p.x - p.y) * .94, 226 - z - .22 * std::abs(p.x - p.y));
		};
		for (int i = 0; i < 7; i++)
		{
			m.quad(point(i, 0), point(i + 1, 0), point(i + 1, 126), point(i, 126),
			       i == 0 || i == 6 ? 110 : shaft);
			m.quad(point(i, 126), point(i + 1, 126), point(i + 1, 138), point(i, 138),
			       i < 3 ? 85 : 26);
		}
		auto p = turn(32, 32, k);
		m.frustum(p.x, p.y, 8, 128, p.x, p.y, 9, 142, {26, 85, 24, 146}, 17);
		m.frustum(p.x, p.y, 9, 142, p.x, p.y, 10, 144, 19,
		          [&](double u, double v, double) {
			          return view(96 + .82 * ((u - p.x) - (v - p.y)),
			                      16 + .41 * ((u - p.x) + (v - p.y)));
		          });
	}
}

sp<Model> Builder::house(bool tall)
{
	auto m = mksp<Model>();
	auto lower = stack({908, 907}), cap = stack({896});
	auto floor = [&](int z)
	{
		auto side = [&](double x, double y, double h)
		{ return lower(32 + x - y, 48 + (x + y) * .5 - (h - z)); };
		auto rear = [&](double x, double y, double h) { return side(-x, -y, h); };
		m->frustum(0, 0, 16, z, 0, 0, 16, z + 32, {rear, side, side, rear}, side);
	};
	floor(0);
	for (int i : {-1, 1})
		for (int j : {-1, 1})
		{
			int x = 9 * i, y = 9 * j;
			if (tall)
			{
				Sides metal{84, 85, 79, 80};
				m->frustum(i * 12, j * 12, 2.7, 32, x, y, 1.9, 47, metal);
				m->frustum(x, y, 1.9, 47, x, y, 1.9, 82, metal);
				m->frustum(x, y, 1.9, 82, x, y, 6, 94, metal);
			}
			else
			{
				for (int d : {-1, 1})
				{
					Sides foot{159, 123, 93, 94};
					m->frustum(x + d * 4, y, 2.8, 32, x + d, y, 2, 47, foot);
					m->frustum(x, y + d * 4, 2.8, 32, x, y + d, 2, 47, foot);
				}
				m->frustum(x, y, 4, 46, x, y, 5, 64, {123, 123, 176, 119}, 119);
			}
		}
	if (tall)
		m->frustum(0, 0, 15, 93, 0, 0, 16, 96, 80, 77);
	else
		floor(64);
	m->frustum(0, 0, 15, 96, 0, 0, 16, 104, 159, [&](double x, double y, double h)
	           { return cap(32 + x - y, 128 - h + (x + y) * .5); });
	return m;
}

namespace
{
void smallHangar(Model &m, const Facade &f)
{
	pitched(m,
	        {{-33, 12},
	         {-31, 20},
	         {-24, 29},
	         {-13, 36},
	         {0, 38},
	         {13, 36},
	         {24, 29},
	         {31, 20},
	         {33, 12}},
	        40, f);
	for (int s : {-1, 1})
	{
		auto &paint = s > 0 ? f.front : f.back;
		int x = s * 33;
		m.quad({x, -22, 11}, {x, 22, 11}, {x, 22, 30}, {x, -22, 30}, paint);
		m.quad({x, -22, 30}, {x, 22, 30}, {s * 24, 22, 30}, {s * 24, -22, 30}, paint);
		for (int y : {-22, 22})
			m.quad({x, y, 11}, {x, y, 30}, {s * 24, y, 30}, {s * 24, y, 11}, paint);
		m.quad({3 * s, -40, 36}, {3 * s, 40, 36}, {3 * s, 40, 46}, {3 * s, -40, 46}, paint);
		for (int y : {-40, 40})
			m.quad({-3, y, 36}, {3, y, 36}, {3, y, 46}, {-3, y, 46}, 121);
	}
	m.quad({-3, -40, 46}, {3, -40, 46}, {3, 40, 46}, {-3, 40, 46}, f.front);
}

void largeHangar(Model &m, const Facade &f)
{
	double profile[][2] = {{0, 73},  {15, 71}, {30, 65}, {40, 59}, {45, 54},
	                       {49, 40}, {51, 26}, {57, 22}, {57, 0}};
	for (int s : {-1, 1})
	{
		auto &paint = s > 0 ? f.front : f.back;
		for (int i = 1; i < 9; i++)
		{
			auto [y, z] = profile[i - 1];
			auto [Y, Z] = profile[i];
			m.quad({-56, s * y, z}, {56, s * y, z}, {56, s * Y, Z}, {-56, s * Y, Z}, paint);
			m.quad({56, s * y, 0}, {56, s * Y, 0}, {56, s * Y, Z}, {56, s * y, z}, f.front);
			m.quad({-56, s * y, 0}, {-56, s * Y, 0}, {-56, s * Y, Z}, {-56, s * y, z},
			       [&](double, double v, double h) { return f.front.project(v, 48, h); });
		}
		m.quad({-39, 0, 79}, {39, 0, 79}, {39, s * 27, 73}, {-39, s * 27, 73}, paint);
		m.quad({-39, s * 27, 73}, {39, s * 27, 73}, {39, s * 27, 63}, {-39, s * 27, 63}, paint);
		for (int x : {-39, 39})
			m.quad({x, 0, 79}, {x, s * 27, 73}, {x, s * 27, 63}, {x, 0, 65},
			       x > 0 ? f.front : f.back);
	}
}

void whiteHall(Model &m, int h)
{
	for (int s : {-1, 1})
	{
		int x = s * 39, y = s * 25;
		m.quad({-39, y, 0}, {39, y, 0}, {39, y, h}, {-39, y, h}, 23);
		m.quad({x, -25, 0}, {x, 25, 0}, {x, 25, 12}, {x, -25, 12}, 25);
		m.quad({0, -25, h}, {x, -25, h}, {x, 25, h}, {0, 25, h}, 16);
		for (int z = h - 16; z >= 0; z -= 16)
		{
			int bands[][3] = {{0, 3, 22}, {3, 5, 10}, {5, 7, 7}, {7, 9, 10}, {9, 16, 20}};
			for (auto [a, b, c] : bands)
				m.quad({x, -25, z + a}, {x, 25, z + a}, {x, 25, z + b}, {x, -25, z + b}, c);
			for (int u : {-34, -26, -18, -10, 10, 18, 26, 34})
			{
				double v = y + s * .1;
				m.quad({u - 3, v, z + 2}, {u + 3, v, z + 2}, {u + 3, v, z + 14}, {u - 3, v, z + 14},
				       18);
			}
		}
		for (int w : {5, 14, 21})
		{
			int X = s * w, z = h + (w == 5 ? 16 : 4);
			m.quad({X, -24, 0}, {X, 24, 0}, {X, 24, z}, {X, -24, z}, 26);
			m.quad({X - 1, -24, z}, {X + 1, -24, z}, {X + 1, 24, z}, {X - 1, 24, z}, 16);
			for (int Y : {-26, 26})
				m.quad({X - 1, Y, 0}, {X + 1, Y, 0}, {X + 1, Y, z}, {X - 1, Y, z}, 21);
		}
	}
	extrusion(m, -4.9, 4.9,
	          {{-24, h}, {-24, h + 11}, {-21, h + 15.9}, {21, h + 15.9}, {24, h + 11}, {24, h}},
	          {16}, 24);
}

void steppedHall(Model &m, const Facade &f)
{
	for (int s : {-1, 1})
	{
		auto &paint = s > 0 ? f.front : f.back;
		auto p = [&](double x, double y, double h) { return Point{x * s, y * s, h}; };
		int steps[][4] = {{0, 9, 39, 35}, {9, 17, 37, 33}, {17, 25, 35, 31}};
		for (auto [z, Z, w, W] : steps)
		{
			m.quad(p(w, -17, z), p(w, 17, z), p(W, 15, Z), p(W, -15, Z), paint);
			m.quad(p(-w, 17, z), p(w, 17, z), p(W, 15, Z), p(-W, 15, Z), paint);
			Paint glass = [&](double x, double y, double)
			{ return f.front.project(-16 + .7 * (std::abs(x) - 18), y * .68, 22); };
			for (int y : {0, -17})
				m.quad(p(0, y, Z), p(w, y, Z), p(w, y + 17, Z), p(0, y + 17, Z),
				       Z == 25 ? glass : 140);
		}
		m.quad(p(4, -28, 0), p(4, 28, 0), p(4, 28, 32), p(4, -28, 32), paint);
		m.quad(p(-4, 28, 0), p(4, 28, 0), p(4, 28, 32), p(-4, 28, 32), paint);
		for (int d : {-1, 1})
			m.quad(p(6, d * 14, 25.1), p(31, d * 14, 25.1), p(31, d * 12, 25.1), p(6, d * 12, 25.1),
			       68);
	}
	m.quad({-4, -28, 32}, {4, -28, 32}, {4, 28, 32}, {-4, 28, 32}, f.front);
}

void terminal(Model &m, const Facade &f)
{
	Paint back = [&](double x, double y, double h) { return f.front.project(-x, -64 - y, h); };
	for (int s : {-1, 1})
	{
		auto p = [&](int x, int y, int z) { return Point{s * x, s * y - 32, z}; };
		auto &paint = s > 0 ? f.front : back;
		m.quad(p(-50, 13, 0), p(50, 13, 0), p(50, 13, 33), p(-50, 13, 33), paint);
		m.quad(p(50, -13, 0), p(50, 13, 0), p(50, 13, 33), p(50, -13, 33), paint);
		m.quad(p(-50, 0, 33), p(50, 0, 33), p(50, 13, 33), p(-50, 13, 33), paint);
		for (int x : {-28, 28})
			m.frustum(x, -32 + s * 13, 2, 0, x, -32 + s * 13, 1, 42, {39, 38, 35, 38}, 33);
	}
	m.frustum(0, -32, 10, 33, 0, -32, 8, 36, 108, 105);
	m.frustum(0, -32, 1, 36, 0, -32, 1, 44, 38);
	m.frustum(0, -32, 2, 42, 0, -32, 5, 46, 21);
	m.frustum(0, -32, 5, 46, 0, -32, 2, 50, {19, 25, 17, 20}, 16);
	for (int x : {-14, 0, 14})
		m.frustum(x, 3, 2, 9, x, -19, 1, 24, {74, 72, 68, 66}, 68);
	int steps[][4] = {{-19, 8, 9, 9}, {8, 14, 9, 4}, {14, 44, 4, 1}};
	for (auto [y, Y, z, Z] : steps)
	{
		m.quad({-30, y, z}, {30, y, z}, {30, Y, Z}, {-30, Y, Z}, f.front);
		for (int x : {-30, 30})
			m.quad({x, y, 0}, {x, Y, 0}, {x, Y, Z}, {x, y, z}, 24);
	}
}
} // namespace

void Builder::tower(Model &m, const Rows &rows, int type)
{
	if (type == 612)
	{
		bool compact = rows.front().size() == 4;
		Rows padded;
		for (auto r : rows)
		{
			if (compact)
				r.insert(r.begin(), 2, 0);
			padded.push_back({r[0], r[1], 0, r[2], r[3], 0, r[4], r[5], 0});
		}
		Facade f(composite(padded, 3), 80, 184);
		Paint back = [&](double x, double y, double h) { return f.front.project(-32 - x, -y, h); };
		Paint reverse = [&](double x, double y, double h)
		{ return f.front.project(-x, 32 - y, h); };
		int steps[][4] = {{0, 14, 27, 27}, {14, 17, 27, 24}, {17, 27, 24, 23}, {27, 36, 23, 15}};
		for (auto [z, Z, w, W] : steps)
			m.frustum(0, 16, w, z, 0, 16, W, Z, {reverse, f.front, f.front, reverse}, f.front);
		Sides walls = {back, f.front, f.front, back};
		m.frustum(-16, 0, 14, 27, -16, 0, 14, 112, walls);
		if (compact)
			m.frustum(-16, 0, 16, 42, -16, 0, 18, 50, {159, 156, 155, 158}, 154);
		for (int s : {-1, 1})
		{
			auto p = [&](double x, double y, double z)
			{ return Point{x * s - 16, compact ? std::max(-16., y * s) : y * s, z}; };
			m.quad(p(-15, 33, 110), p(15, 33, 110), p(15, 33, 114), p(-15, 33, 114), 159);
			m.quad(p(-15, 0, 114), p(15, 0, 114), p(15, 33, 114), p(-15, 33, 114),
			       s > 0 ? f.front : back);
			m.quad(p(15, -33, 110), p(15, 33, 110), p(15, 33, 114), p(15, -33, 114), 158);
			m.quad(p(-15, 0, 110), p(15, 0, 110), p(15, 33, 110), p(-15, 33, 110), 159);
			for (int y : {-9, 4})
				m.quad(p(14.1, y, 42), p(14.1, y + 5, 42), p(14.1, y + 5, 110), p(14.1, y, 110),
				       11);
			m.frustum(-16, 0, 1, 135, -16, s * 9, .55, 144, 21, 17);
		}
		m.frustum(-16, 0, 15, 114, -16, 0, 15, 132, walls, f.front);
		m.frustum(-16, 0, 4, 132, -16, 0, 3, 136, 20, 17);
		if (compact)
			for (auto &q : m.quads)
				for (auto &p : q.points)
					p.y -= 16;
		return;
	}
	if (type == 706)
	{
		Rows padded;
		for (auto &r : rows)
			padded.push_back({r[0], 0, r[1], 0});
		auto view = composite(padded, 2);
		Facade f(view, 48, 136);
		double profile[][2] = {{9, 11},  {27, 11}, {28, 11.5}, {29, 11}, {62, 11}, {63, 11.5},
		                       {64, 11}, {74, 11}, {97, 14},   {99, 14}, {99, 12}, {95, 12}};
		auto pt = [](int j, double r, double z)
		{ return Point{r * cos(j * pi / 12), r * 1.17 * sin(j * pi / 12), z}; };
		Paint paint = [&](double x, double y, double h)
		{ return view(clamp(46 + (x - y) * .76, 33., 58.), 136 + (x + y) * .5 - h); };
		for (int i = 0; i < 24; i++)
		{
			for (int j = 1; j < 12; j++)
			{
				auto [z, r] = profile[j - 1];
				auto [Z, R] = profile[j];
				Paint color = j == 9 || j == 10  ? 16
				              : j == 11          ? 26
				              : j == 8           ? (i % 6 ? 85 : 87)
				              : j == 2 || j == 5 ? 108
				                                 : paint;
				m.quad(pt(i, r, z), pt(i + 1, r, z), pt(i + 1, R, Z), pt(i, R, Z), color,
				       .88 + .12 * sin(i * pi / 12));
			}
			m.quad({0, 0, 95}, pt(i, 12, 95), pt(i + 1, 12, 95), {0, 0, 95}, f.front);
		}
		for (int s : {-1, 1})
		{
			auto p = [&](int x, int y, int z) { return Point{x * s, y * s, z}; };
			m.quad(p(-16, 27, 0), p(16, 27, 0), p(16, 27, 10), p(-16, 27, 10), 24);
			m.quad(p(16, -27, 0), p(16, 27, 0), p(16, 27, 10), p(16, -27, 10), 147);
			m.quad(p(-16, 0, 10), p(16, 0, 10), p(16, 27, 10), p(-16, 27, 10),
			       s > 0 ? f.front : f.back);
			m.frustum(0, 23 * s, 3, 10, 0, 13 * s, 2, 42, {123, 75, 68, 69});
			m.frustum(12 * s, 0, 1, 10, 14 * s, 0, 1, 100, {75, 71, 67, 69});
		}
		m.quad({-14, -1, 100}, {14, -1, 100}, {14, 1, 100}, {-14, 1, 100}, 68);
		return;
	}
	auto view = composite(rows, type == 889 ? 1 : 2);
	if (type == 656)
	{
		int h = 16 * rows.size();
		Facade f(view, 80, h + 24);
		Paint back = [&](double x, double y, double z) { return f.front.project(-10 - x, -y, z); };
		for (int s : {1, -1})
		{
			auto p = [&](int x, int y, int z) { return Point{s * (x + 5) - 5, s * y, z}; };
			auto &paint = s > 0 ? f.front : back;
			m.quad(p(-30, 15, 0), p(20, 15, 0), p(20, 15, h - 23), p(-30, 15, h - 23), paint);
			m.quad(p(20, 15, 0), p(20, -15, 0), p(20, -15, h - 23), p(20, 15, h - 23), paint);
		}
		int fins[] = {-30, -19, -7, 6, 20};
		for (int i = 0; i < 5; i++)
		{
			int x = fins[i], top = h - (i == 0 || i == 4 ? 8 : 1);
			for (int j = 0; j < 12; j++)
			{
				double y = -16 + j * 32. / 12, Y = y + 32. / 12, z = top - 6 * y * y / 256,
				       Z = top - 6 * Y * Y / 256;
				for (int d : {-1, 1})
					m.quad({x + d, y, h - 23}, {x + d, Y, h - 23}, {x + d, Y, Z}, {x + d, y, z},
					       [&](double, double v, double a)
					       { return view(80 + x - d * v, h + 24 + (x + d * v) * .5 - a); });
				m.quad({x - 1, y, z}, {x + 1, y, z}, {x + 1, Y, Z}, {x - 1, Y, Z}, 17);
			}
			for (int y : {-16, 16})
				m.quad({x - 1, y, h - 23}, {x + 1, y, h - 23}, {x + 1, y, top - 6},
				       {x - 1, y, top - 6}, 19);
			if (i < 4)
			{
				int X = fins[i + 1];
				m.quad({x, -15, h - 23}, {X, -15, h - 23}, {X, 15, h - 23}, {x, 15, h - 23}, 131);
			}
		}
		return;
	}
	for (int k = 0; k < 4; k++)
	{
		auto p = [&](double x, double y, double z) { return rotate(x, y, z, k); };
		if (type == 889)
		{
			auto pt = [&](int i, int r, int z)
			{ return p(r * cos(i * pi / 16), r * sin(i * pi / 16), z); };
			int profile[][2] = {{0, 12},  {14, 12}, {16, 14}, {18, 14}, {20, 10},
			                    {45, 10}, {48, 12}, {50, 12}, {52, 9},  {69, 9},
			                    {71, 12}, {73, 12}, {76, 9},  {81, 8},  {83, 9},
			                    {84, 9},  {89, 7},  {95, 2},  {96, 0}};
			Paint paint = [&](double x, double y, double h)
			{
				auto a = turn(x, y, -k);
				return view(34 + (a.x - a.y) * .83, 112 + (a.x + a.y) * .5 - h);
			};
			double light[] = {1, .94, .84, .93};
			for (int i = 0; i < 8; i++)
				for (int j = 1; j < 19; j++)
				{
					auto [z, r] = profile[j - 1];
					auto [Z, R] = profile[j];
					Paint surface = Z >= 89                                    ? (i < 4 ? 207 : 209)
					                : Z == 18 || Z == 50 || Z == 73 || Z == 84 ? 32
					                                                           : paint;
					m.quad(pt(i, r, z), pt(i + 1, r, z), pt(i + 1, R, Z), pt(i, R, Z), surface,
					       light[k]);
				}
			int outline[][2] = {{0, 15}, {12, 16}, {55, 16}, {65, 14}, {72, 11}, {79, 6}};
			for (int j = 1; j < 6; j++)
			{
				auto [z, r] = outline[j - 1];
				auto [Z, R] = outline[j];
				for (int d : {-1, 1})
				{
					m.quad(p(5, 3 * d, z), p(r, 3 * d, z), p(R, 3 * d, Z), p(5, 3 * d, Z),
					       d < 0 ? 109 : 108);
					m.quad(p(r, 3 * d, z), p(r + 1, 0, z), p(R + 1, 0, Z), p(R, 3 * d, Z),
					       j > 3 ? 106 : 109, d < 0 ? .86 : 1);
				}
			}
			continue;
		}
		int profile[][2] = {{0, 22},  {55, 22},  {58, 21},  {60, 20}, {61, 27},
		                    {65, 27}, {106, 23}, {111, 22}, {112, 20}};
		Paint skin = [&](double x, double y, double h)
		{
			auto a = turn(x, y, -k);
			return view(64 + clamp((a.x - a.y) * .88, -25., 25.),
			            clamp(169 + (a.x + a.y) / 2 - h, 54., 162.));
		};
		auto corner = [&](int r, int z, int j)
		{ return p(r * (.51 + .49 * cos(j * pi / 16)), r * (.51 + .49 * sin(j * pi / 16)), z); };
		double light[] = {1, .94, .89, .93};
		for (int i = 1; i < 9; i++)
		{
			auto [z, r] = profile[i - 1];
			auto [Z, R] = profile[i];
			for (int j = 0; j < 8; j++)
			{
				m.quad(corner(r, z, j), corner(r, z, j + 1), corner(R, Z, j + 1), corner(R, Z, j),
				       Z >= 111  ? 69
				       : Z == 61 ? 74
				                 : skin,
				       (.87 + .13 * sin(j * pi / 8)) * light[k]);
				if (Z == 112)
					m.quad({0, 0, Z}, corner(R, Z, j), corner(R, Z, j + 1), {0, 0, Z}, 68);
			}
			for (int s : {-1, 1})
			{
				Paint panel = [&](double x, double y, double h)
				{
					return view(64 + s * (16 - std::min(std::abs(x), std::abs(y)) * .8),
					            clamp(166 - h, 54., 160.));
				};
				m.quad(p(r, 0, z), p(r, .51 * r * s, z), p(R, .51 * R * s, Z), p(R, 0, Z),
				       Z > 106 ? 69 : panel, .94);
				m.quad(p(r + .3, 0, z), p(r + .3, 1.2 * s, z), p(R + .3, 1.2 * s, Z),
				       p(R + .3, 0, Z), s < 0 ? 108 : 106);
				if (Z == 112)
					m.quad({0, 0, Z}, p(R, 0, Z), p(R, .51 * R * s, Z), {0, 0, Z}, 68);
			}
		}
		auto leaf = [&](int i, int j)
		{
			double a = i * .1, b = j * pi / 6, w = 8 * sin(pi * a);
			return p(26 * a, w * cos(b), 110 + 17 * a + w * .72 * sin(b));
		};
		int color[] = {108, 106, 104, 105, 106, 107, 108, 109, 110, 110, 109, 108};
		double gain[] = {1, 1.05, .89, .95};
		for (int i = 0; i < 10; i++)
			for (int j = 0; j < 12; j++)
				m.quad(leaf(i, j), leaf(i + 1, j), leaf(i + 1, j + 1), leaf(i, j + 1), color[j],
				       gain[k]);
	}
	if (type == 417)
		m.frustum(0, 0, 12, 0, 0, 0, 12, 112, 73, 68);
}

void Builder::landmark(Model &m, const Rows &rows, int type)
{
	switch (type)
	{
		case 694:
			twinPlant(m, rows);
			break;
		case 257:
		{
			int n = rows.front().size() / 2;
			Rows padded(rows.size(), std::vector<int>(n * n));
			for (size_t z = 0; z < rows.size(); z++)
				for (int i = 0; i < n; i++)
					std::copy_n(rows[z].begin() + 2 * i, 2, padded[z].begin() + n * i);
			pitched(m, {{-32, 30}, {-27, 34}, {-16, 40}, {0, 44}, {16, 40}, {27, 34}, {32, 30}},
			        16 * n, {composite(padded, n), 32. + 16 * n, 64. + 8 * n});
			break;
		}
		case 234:
		{
			Facade f{composite(rows, 2), 64, 64};
			m.frustum(0, 0, 26, 0, 0, 0, 26, 33, f.walls);
			m.frustum(0, 0, 28, 33, 0, 0, 28, 34, f.walls);
			m.frustum(0, 0, 28, 34, 0, 0, 0, 40, f.walls);
			for (int y : {-16, 16})
				m.frustum(3, y, 7, 35, 3, y, 5, 40, 19, 17);
			break;
		}
		case 268:
			whiteHall(m, 16 * int(rows.size()) - 20);
			break;
		case 281:
			steppedHall(m, {composite(rows, 3), 112, 72});
			break;
		case 301:
			smallHangar(m, {composite(rows, 3), 96, 96});
			break;
		case 782:
			largeHangar(m, {composite(rows, 4), 128, 144});
			break;
		case 350:
			terminal(m, {composite(rows, 4), 144, 104});
			break;
		case 639:
			pitched(m,
			        {{-37, 26},
			         {-25, 26},
			         {-24, 29},
			         {-13, 32},
			         {0, 33},
			         {13, 32},
			         {24, 29},
			         {25, 26},
			         {37, 26}},
			        16, {composite({{634, 633, 632}, {639, 638, 636}}, 3), 139, 69.5});
			for (auto &q : m.quads)
				for (auto &p : q.points)
					p.x += 11;
			break;
		case 654:
		{
			Facade f{composite(rows, 2), 80, 56};
			auto canopy = composite({{634, 633, 632}, {639, 638, 636}}, 3);
			for (int s : {-1, 1})
			{
				int x = 32 * s, y = 16 * s;
				m.quad({x, -16, 0}, {x, 16, 0}, {x, 16, 32}, {x, -16, 32},
				       s > 0 ? f.front : f.back);
				m.quad({-32, y, 0}, {32, y, 0}, {32, y, 32}, {-32, y, 32},
				       [&](double a, double, double h)
				       { return canopy(123 + s * a, 77 + s * a * .5 - h); });
			}
			m.quad({-32, -16, 32}, {32, -16, 32}, {32, 16, 32}, {-32, 16, 32}, 133);
			break;
		}
		case 655:
			m.frustum(0, 0, 15, 0, 0, 0, 15, 12, {135, 133, 131, 135}, 131);
			for (int x = -12; x <= 12; x += 4)
			{
				m.quad({x, -14, 12}, {x + 2, -14, 12}, {x + 2, 14, 12}, {x, 14, 12}, 135);
				m.quad({x, -15.1, 3}, {x + 2, -15.1, 3}, {x + 2, -15.1, 10}, {x, -15.1, 10}, 130);
			}
			break;
		case 889:
		case 417:
		case 612:
		case 656:
		case 706:
			tower(m, rows, type);
			break;
		default:
			architecture(m, rows, type);
	}
}

namespace
{
void sunBeds(Model &m, const Rows &rows)
{
	const auto &base = rows.front();
	int n = std::find(base.begin(), base.end(), 248) - std::find(base.begin(), base.end(), 246) + 1;
	int w = 16 * n, d = 16 * (int(base.size()) / n);
	bool posts = base.front() == 364;
	extrusion(m, -w, w,
	          {{-d, 0},
	           {-d, 16},
	           {d - (posts ? 70 : 55), 16},
	           {d - (posts ? 68 : 54), 15},
	           {d - (posts ? 56 : 53), 15},
	           {d - (posts ? 53 : 51), 8},
	           {d, 8},
	           {d, 0}},
	          {75, 140, 140, 140, 73, 140, 141}, 140);
	for (int x = 32 - w; x < w; x += 32)
		m.quad({x - 1, d - 53, 8.1}, {x + 1, d - 53, 8.1}, {x + 1, d - 7, 8.1}, {x - 1, d - 7, 8.1},
		       74);
	for (int y : {d - 52, d - 28, d - 7})
		m.quad({1 - w, y, 8.1}, {w - 1, y, 8.1}, {w - 1, y + 1, 8.1}, {1 - w, y + 1, 8.1}, 73);
	for (int x = 16 - w; x < w; x += 32)
		for (int y : {d - 40, d - 16})
		{
			auto p = [&](int i, int j)
			{
				double a = i * pi / 8, b = j * pi / 10, r = 9 * cos(b);
				return Point{x + r * cos(a), y + r * sin(a), 8 + 7 * sin(b)};
			};
			auto copper = [&](double u, double v, double z)
			{ return paint(247, (u - x) * .61 - 1, (v - y) * .61 + 2, 6 + (z - 8) * .82); };
			for (int i = 0; i < 16; i++)
				for (int j = 0; j < 5; j++)
					m.quad(p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1), copper);
		}
	for (int y = -d + (posts ? 24 : 8); y <= d - 56; y += 32)
	{
		std::vector<UV> roof{{y - 8, 15}, {y - 8, 21}, {y - 6, 25}, {y - 2, 28},
		                     {y + 2, 28}, {y + 6, 25}, {y + 8, 21}, {y + 8, 15}};
		extrusion(m, 10 - w, w - 10, roof, {228, 226, 225, 224, 225, 226, 68}, 68);
		for (auto &p : roof)
			p.y += .35;
		for (double x = 10 - w; x <= w - 11; x += 7.5)
			extrusion(m, x, x + 1, roof, {68}, 69);
	}
	if (posts)
		for (int x : {7 - w, w - 7})
			m.frustum(x, 18 - d, 5, 16, x, 18 - d, 3, 26, {74, 73, 68, 69}, 67);
}

void works(Model &m, int extra)
{
	capsule(m, -32, 8, 15, {80, 86, 91, 95, 98}, {27, 11, 10, 25}, 23);
	for (double z = 98; z < 98 + extra; z += 16)
		capsule(m, -32, 8, 15, {z, z + 12, z + 16}, {27, 25}, 23);
	extrusion(m, -47, 46, {{-14, 69}, {-14, 78}, {-8, 80}, {8, 80}, {14, 78}, {14, 69}},
	          {27, 25, 23, 25, 27}, 26);
	m.frustum(-32, 0, 14, 0, -32, 0, 12, 69, {147, 26, 27, 146}, 23);
	m.frustum(3, 0, 12, 0, 3, 0, 10, 30, {146, 26, 27, 146}, 23);
	m.frustum(0, 0, 6, 30, 0, 0, 6, 69, {27, 228, 225, 26});
	for (int y : {-8, 8})
	{
		m.frustum(10, y, 3, 24, 19, y, 3, 38, {75, 73, 68, 69});
		m.frustum(19, y, 3, 38, 39, y, 3, 69, {229, 228, 225, 226});
	}
	for (int z : {42, 52, 62})
		m.frustum(-32, 0, 13, z, -32, 0, 14, z + 4, {108, 106, 104, 107}, 105);
	const Point path[] = {{-43, 18, 0},     {-43, 26, 0},  {-41, 30, .75}, {-37, 32, pi / 2},
	                      {-1, 32, pi / 2}, {3, 30, 2.39}, {5, 26, pi},    {5, 18, pi}};
	auto pipe = [&](int i, int j)
	{
		Point a = path[i];
		double b = j * pi / 6;
		return Point{a.x - 3 * cos(a.z) * cos(b), -5 + 3 * sin(b),
		             80 + extra + a.y + 3 * sin(a.z) * cos(b)};
	};
	constexpr int colors[] = {55, 105, 106, 107, 108, 109, 110, 109, 108, 107, 106, 104};
	for (int i = 1; i < 8; i++)
		for (int j = 0; j < 12; j++)
			m.quad(pipe(i - 1, j), pipe(i, j), pipe(i, j + 1), pipe(i - 1, j + 1), colors[j]);
	for (int x : {-43, 5})
		m.frustum(x, -5, 4, 98 + extra, x, -5, 4, 100 + extra, 146, 27);
}

void redBays(Model &m)
{
	extrusion(m, -48, 1, {{-32, 0}, {-32, 32}, {32, 32}, {32, 0}}, {26}, 27);
	for (int y : {-16, 16})
		m.quad({1.1, y - 12, 4}, {1.1, y + 12, 4}, {1.1, y + 12, 30}, {1.1, y - 12, 30}, 147);
	for (int y : {-32, 0, 32})
	{
		extrusion(m, 0, 40, {{y - 2, 0}, {y - 2, 32}, {y + 2, 32}, {y + 2, 0}}, {25, 24, 23}, 26);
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

void terraces(Model &m)
{
	std::vector<UV> profile{{-46, 0}}, ribs{{-48, 0}};
	std::vector<Paint> paints;
	for (int i = 0; i < 4; i++)
	{
		int y = -46 + 10 * i, z = 34 + 16 * i;
		profile.insert(profile.end(), {{y, z},
		                               {y, z + 6},
		                               {y + 1, z + 9},
		                               {y + 3, z + 11},
		                               {y + 5, z + 12},
		                               {y + 10, z + 12}});
		paints.insert(paints.end(), {i ? 79 : 81, 9, 8, 7, 6, 64});
		ribs.insert(ribs.end(), {{y - 2, z + 14}, {y + 8, z + 14}});
	}
	for (auto p : {&profile, &ribs})
		for (int i = int(p->size()) - 1; i >= 0; i--)
			p->push_back({-(*p)[i].x, (*p)[i].y});
	paints.push_back(64);
	for (int i = int(paints.size()) - 2; i >= 0; i--)
		paints.push_back(paints[i]);
	extrusion(m, -47, 31, profile, paints, 85);
	for (int x = -48; x <= 28; x += 19)
		extrusion(m, x, x + 4, ribs, {64}, 83);
}

void arboretum(Model &m, Sheet view)
{
	auto end = [=](double x) {
		return [=](double, double y, double z)
		{ return view(112 + x - y, 120 + (x + y) * .5 - z); };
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
		          {108, 106, 106, 106, 106, 108}, end(48));
		m.quad({-48, y - 12, 20}, {-48, y - 11, 21}, {48, y - 11, 21}, {48, y - 12, 20}, 97);
	}
	extrusion(m, -10, 10, {{-64, 0}, {-32, 35}, {-12, 36}, {12, 36}, {32, 35}, {64, 0}}, {151},
	          156);
	extrusion(
	    m, -11, 11,
	    {{-12, 35}, {-12, 54}, {-10, 59}, {-6, 62}, {0, 63}, {6, 62}, {10, 59}, {12, 54}, {12, 35}},
	    {156, 151, 151, 149, 150, 151, 151, 155}, end(11));
}
} // namespace

// Duplicate each texel and extend the edges so the 2:1 bake preserves lettering.
Sheet Builder::detail(int w, int h, const std::function<int(int, int)> &sample)
{
	auto view = sheet(2 * w + 4, 2 * h + 4, 8);
	for (int y = 0; y < h + 2; y++)
		for (int x = 0; x < w + 2; x++)
		{
			int c = sample(clamp(x - 1, 0, w - 1), clamp(y - 1, 0, h - 1));
			for (int i = 0; i < 2; i++)
				for (int j = 0; j < 2; j++)
					pixel(view.x + 2 * x + i, view.y + 2 * y + j) = c;
		}
	return view;
}

void Builder::starport(Model &m, const Rows &rows)
{
	// Read the sign separately: its sprite overlaps the front lintel.
	auto front = [&](int u, int h, bool sign)
	{
		int c = 0;
		for (int k = sign ? 6 : 0; k <= (sign ? 6 : 5); k++)
			for (int y = sign ? 0 : 1; y <= 1; y++)
				for (int x = 1; x <= 6; x++)
				{
					int a = 128 + u - 32 * (1 + x - y),
					    b = 112 + int(floor(u * .5)) - h + 16 * (k - x - y);
					if (int color = sprite(rows[k][8 * y + x], a, b))
						c = color;
				}
		return c;
	};
	auto crown = detail(160, 42,
	                    [&](int x, int y)
	                    {
		                    int c = front(x - 77, 98 - y, false);
		                    return y < 6 && (c < 66 || c > 75) ? front(-39, 83 - y, false) : c;
	                    });
	auto doors = detail(160, 50, [&](int x, int y) { return front(x - 77, 56 - y, false); });
	auto letters = detail(42, 14, [&](int x, int y)
	                      { return front(-12 + 38 * (x / 14) + x % 14, 149 - y, true); });
	auto panel = [&](Sheet wall, int l, int r, double y, int z, int Z, int v, int V)
	{
		m.quad({l, y, z}, {r, y, z}, {r, y, Z}, {l, y, Z}, [&](double x, double, double h)
		       { return wall(2 + 2 * (x + 80), 2 + 2 * (h == z ? v : V)); });
	};
	extrusion(m, -94, 94, {{-31, 0}, {-31, 64}, {31, 64}, {31, 0}}, {27, 25, 147}, 27);
	panel(doors, -13, 13, 31.2, 0, 20, 50, 29);
	m.frustum(0, 20, 13, 20, 0, 20, 13, 84, 27, 23);
	panel(doors, -13, 13, 33.1, 20, 48, 29, 0);
	panel(crown, -13, 13, 33.1, 48, 84, 42, 1);
	for (int s : {-1, 1})
	{
		for (int x : {13, 52})
		{
			int a = s * x, b = s * (x == 13 ? 52 : 76);
			panel(doors, a, b, 32.1, 0, 48, 50, 0);
			panel(crown, a, b, 32.1, 48, 79, 42, 9);
		}
		m.frustum(s * 85, 23, 9.2, 0, s * 85, 23, 9.2, 63, 27, 26);
		for (int z : {5, 9, 13, 33, 37, 41, 53, 57, 61})
			m.frustum(s * 90, 28, 5, z, s * 90, 28, 5, z + 1, 23);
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
	          {27, 24, 23, 24, 27}, 26);
	for (int s : {-1, 1})
		m.frustum(65 * s, 0, 14, 81, 75 * s, 0, 3, 95, 25, 23);
	capsule(m, -42, 42, 15, {81, 91, 94}, {27, 24}, 23);
	capsule(m, -51, 51, 19, {94, 97}, {27}, 23);
	for (int i = 0; i < 3; i++)
	{
		int x = (i - 1) * 38;
		auto p = [&](int u, double y, int z) { return Point{x + u, y, 97 + z}; };
		for (int y : {-2, 2})
			m.quad(p(-10, y, 0), p(2, y, 0), p(10, y, 22), p(-10, y, 22), 71);
		m.quad(p(-10, 2.1, 4), p(4, 2.1, 4), p(4, 2.1, 18), p(-10, 2.1, 18),
		       [&](double a, double, double h)
		       { return letters(2 + 2 * (14 * i + a - x + 10), 2 + 2 * (115 - h)); });
		m.quad(p(-10, -2, 22), p(10, -2, 22), p(10, 2, 22), p(-10, 2, 22), 68);
		for (int u : {-10, 10})
			m.quad(p(u < 0 ? u : 2, -2, 0), p(u < 0 ? u : 2, 2, 0), p(u, 2, 22), p(u, -2, 22), 74);
	}
}

void Builder::senate(Model &m)
{
	auto arcade = detail(8, 16, [&](int x, int y) { return sprite(780, 16 + x, 10 + y); });
	auto ribbon = detail(7, 14, [&](int x, int y) { return sprite(775, 34 + x, 18 + y); });
	auto glazing = detail(7, 10, [&](int x, int y) { return sprite(753, 38 + x, 21 + y); });
	auto bay = [&](Point a, Point b, int top, Sheet sample)
	{
		m.quad(a, b, {b.x, b.y, top}, {a.x, a.y, top},
		       [&](double x, double y, double z) {
			       return sample(x == a.x && y == a.y ? 2 : sample.w - 2,
			                     z == top ? 2 : sample.h - 2);
		       });
	};
	auto drum = [&](int x, int rx, int ry, int z, int Z, auto color, bool cap = false)
	{
		auto p = [&](int i, int h)
		{ return Point{x + rx * cos(i * pi / 24), ry * sin(i * pi / 24), h}; };
		for (int i = 0; i < 48; i++)
		{
			m.quad(p(i, z), p(i + 1, z), p(i + 1, Z), p(i, Z), color(i));
			if (cap)
				m.quad({x, 0, Z}, p(i, Z), p(i + 1, Z), {x, 0, Z}, 64);
		}
	};
	drum(-23, 68, 74, 0, 14, [](int i) { return i % 2 ? 85 : 84; });
	drum(-23, 70, 76, 14, 16, [](int) { return 80; }, true);
	for (int s : {-1, 1})
	{
		auto p = [&](int i, double r, int z)
		{ return Point{80 - r * cos(i * pi / 32), s * (28 + r * sin(i * pi / 32)), z}; };
		for (int i = 0; i < 16; i++)
		{
			bay(p(i, 52, 0), p(i + 1, 52, 0), 20, arcade);
			auto v = p(i, 51.9, 0);
			m.frustum(v.x, v.y, .55, 0, v.x, v.y, .55, 20, {84, 84, 82, 83}, 80);
			bay(p(i, 82, 0), p(i + 1, 82, 0), 20, ribbon);
			for (int r : {52, 82})
				m.quad(p(i, r, 20), p(i + 1, r, 20), p(i + 1, r, 21), p(i, r, 21), 80);
			m.quad(p(i, 52, 21), p(i, 82, 21), p(i + 1, 82, 21), p(i + 1, 52, 21), 64);
		}
		m.quad(p(0, 52, 0), p(0, 82, 0), p(0, 82, 21), p(0, 52, 21), 85);
		for (int y = 80; y < 110; y += 5)
		{
			bay({80, s * y, 0}, {80, s * (y + 5), 0}, 20, ribbon);
			m.frustum(80, s * y, .55, 0, 80, s * y, .55, 20, 83, 80);
		}
		m.quad(p(16, 52, 20), p(16, 82, 20), p(16, 82, 21), p(16, 52, 21), 80);
		auto gate = [&](int v) { return Point{56 - (v - 16) * .8, s * v, 0}; };
		for (int y = 16; y < 52; y += 6)
		{
			auto a = gate(y), b = gate(y + 6);
			bay(a, b, 17, arcade);
			m.quad({a.x, a.y, 17}, {b.x, b.y, 17}, {20, b.y, 16.2}, {20, a.y, 16.2}, 64);
		}
	}
	for (int s : {-1, 1})
		for (int i = 0; i < 4; i++)
		{
			int y = s * (29 - 4 * i), z = 26 + 10 * i;
			m.frustum(5, y, 5, 16, 5, y, 5, z, {147, 27, 146, 147}, 23);
		}
	drum(22, 23, 21, 16, 56, [](int i) { return i < 6 || i >= 42 ? 86 : 81; });
	auto pane = [](int i)
	{ return Point{22 + 23.2 * cos(i * pi / 24), 21.2 * sin(i * pi / 24), 16}; };
	for (int i = -6; i < 6; i += 2)
		bay(pane(i), pane(i + 2), 56, glazing);
	drum(22, 24, 22, 56, 58, [](int) { return 78; }, true);
	drum(22, 16, 15, 58, 62, [](int) { return 133; });
	drum(22, 17, 16, 62, 64, [](int) { return 81; }, true);
	auto dome = [](int i, int j)
	{
		double a = i * pi / 12, b = j * pi / 10, r = 9 * cos(b);
		return Point{22 + r * cos(a), r * sin(a), 64 + 8 * sin(b)};
	};
	constexpr int colors[] = {27, 25, 22, 19, 17};
	for (int i = 0; i < 24; i++)
		for (int j = 0; j < 5; j++)
			m.quad(dome(i, j), dome(i + 1, j), dome(i + 1, j + 1), dome(i, j + 1), colors[j]);
	for (int s : {-1, 1})
	{
		int y = 15 * s;
		m.frustum(56, y, 4.5, 0, 56, y, 3.5, 14, {83, 84, 81, 84}, 64);
		extrusion(m, 48, 61, {{10 * s, 13}, {10 * s, 18}, {22 * s, 22}, {25 * s, 22}, {25 * s, 13}},
		          {82, 64, 64, 82}, 81);
	}
	extrusion(m, 40, 60, {{-12, 11}, {-12, 18}, {12, 18}, {12, 11}}, {83, 64, 83}, 84);
	for (int y : {-9, 9})
		m.frustum(22, y, 1.4, 64, 22, y, .65, 80, {26, 27, 24, 25}, 21);
}

void Builder::architecture(Model &m, const Rows &rows, int t)
{
	if (t == 357)
		m.frustum(0, 0, 16, 0, 0, 0, 16, 32, {27, 27, 25, 25}, 87);
	else if (t == 484)
		m = *authored("port-wall-" + std::to_string(rows[0][0] == 496 ? 488 : rows[0][0]));
	else if (t == 478)
		m = *authored("port-fin");
	else if (t == 497 || t == 506)
		m = *authored("port-dish-" + std::to_string(t));
	else if (t == 498 || t == 509)
	{
		int s = t == 498 ? 1 : -1;
		m.frustum(s * 14, 0, 14, 0, -s * 8, 0, 5, 12, 27, 23);
	}
	else if (t == 244)
		sunBeds(m, rows);
	else if (t == 232)
	{
		for (int x : {-32, 32})
			capsule(m, x, x, 15.9, {0, 12, 14, 16}, {188, 226, 20}, 20);
		capsule(m, -32, 32, 15.9, {16, 22, 24, 28}, {188, 226, 19}, 17);
		capsule(m, -32, 32, 16, {28, 29.5}, {187}, 16);
	}
	else if (t == 401)
		works(m, 16 * (int(rows.size()) - 7));
	else if (t == 319)
		redBays(m);
	else if (t == 719)
		terraces(m);
	else if (t == 504)
		starport(m, rows);
	else if (t == 781)
		senate(m);
	else if (t == 362)
	{
		Rows padded;
		for (const auto &row : rows)
		{
			auto &r = padded.emplace_back();
			for (size_t i = 0; i < row.size(); i++)
			{
				r.push_back(row[i]);
				if (i % 3 == 2)
					r.push_back(0);
			}
		}
		arboretum(m, composite(padded, 4));
	}
}

namespace
{
void rings(Model &m, double x, double y, const std::vector<Course> &profile, int steps = 48)
{
	auto point = [&](int i, const Course &c)
	{
		double a = i * 2 * pi / steps;
		return Point{x + c.radius * cos(a), y + c.radius * sin(a), c.height};
	};
	for (int i = 0; i < steps; i++)
	{
		double light = .9 + .1 * sin(2 * pi * (i + .5) / steps);
		for (size_t j = 1; j < profile.size(); j++)
		{
			const auto &a = profile[j - 1], &b = profile[j];
			m.quad(point(i, a), point(i + 1, a), point(i + 1, b), point(i, b), b.finish,
			       b.finish.project ? 1 : light);
		}
	}
}

void podium(Model &m, const Rows &rows)
{
	rings(m, 0, 0, {{39, 0}, {39, 3, 74}, {38, 3, 70}, {38, 14, 72}, {36, 16, 68}, {0, 16, 69}});
	constexpr int wings[] = {14, 4, 1, 11}, corners[] = {15, 12, 0, 3};
	for (int k = 0; k < 4; k++)
	{
		auto point = [&](int i, int j)
		{
			double a = i * pi / 20, b = j * pi / 24;
			return rotate(27 * cos(a), 34 + 13 * sin(a) * cos(b), 21 * sin(a) * sin(b), k);
		};
		if (rows[0][wings[k]])
			for (int i = 0; i < 20; i++)
				for (int j = 0; j < 24; j++)
				{
					double shine = std::hypot((i - 9) / 10., (j - 7) / 9.);
					int c = k == 0 || k == 3 ? 224 + int(round(shine * 4)) : 227 + int(shine * 2);
					m.quad(point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1),
					       std::min(229, c));
				}
		int corner = corners[k], rise = rows[2][corner] ? 42 : rows[1][corner] ? 30 : 0;
		if (!rise)
			continue;
		auto edge = [&](int i, int side)
		{
			double a = i * pi / 24, u = 41 + 14 * cos(a), v = side * 2;
			return rotate(u + v, u - v, rise * sin(a), k);
		};
		for (int i = 0; i < 24; i++)
		{
			for (int s : {-1, 1})
			{
				auto a = edge(i, s), b = edge(i + 1, s);
				m.quad({a.x, a.y, 0}, {b.x, b.y, 0}, b, a, 107);
			}
			m.quad(edge(i, -1), edge(i + 1, -1), edge(i + 1, 1), edge(i, 1), 105);
		}
	}
}

void blueVault(Model &m, int t)
{
	auto pt = [&](double u, double v, double z)
	{ return t == 481 || t == 489 ? Point{v, u, z} : Point{u, v, z}; };
	auto curve = [&](double u, int i, double r)
	{ return pt(u, r * cos(i * pi / 16), 6 + r * sin(i * pi / 16)); };
	constexpr int colors[] = {134, 133, 132, 131, 130, 10, 9, 8, 7, 8, 9, 10, 131, 132, 133, 134};
	for (int i = 0; i < 16; i++)
	{
		m.quad(curve(-16, i, 10), curve(16, i, 10), curve(16, i + 1, 10), curve(-16, i + 1, 10),
		       colors[i]);
		if (t == 489)
			for (int x : {-9, 7})
				m.quad(curve(x, i, 10.5), curve(x + 2, i, 10.5), curve(x + 2, i + 1, 10.5),
				       curve(x, i + 1, 10.5), i < 8 ? 70 : 68);
		for (int x : {-16, 16})
			m.quad(curve(x, i, 10), curve(x, i + 1, 10), curve(x, i + 1, 7), curve(x, i, 7), 26);
	}
	for (int s : {-1, 1})
	{
		for (int r : {7 * s, 10 * s})
			m.quad(pt(-16, r, 0), pt(16, r, 0), pt(16, r, 6), pt(-16, r, 6), 25);
		m.quad(pt(-16, 0, 0), pt(16, 0, 0), pt(16, s * 10, 0), pt(-16, s * 10, 0), 26);
	}
}

void landing(Model &m, int t)
{
	if (t == 142)
	{
		extrusion(m, -16, 16, {{-16, 0}, {-16, 13}, {16, 13}, {16, 0}}, {74, 140, 73}, 75);
		extrusion(m, -7, 7, {{-16, 0}, {-16, 15}, {16, 15}, {16, 0}}, {10, 8, 10}, 10);
	}
	else if (t == 159)
	{
		for (int z : {0, 8})
		{
			m.frustum(0, 0, 14, z, 0, 0, 16, z + 5, {27, 229, 105, 108});
			m.frustum(0, 0, 16, z + 5, 0, 0, 16, z + 8, {147, 26, 27, 87}, 241);
		}
	}
	else if (t == 226)
	{
		m.frustum(0, 0, 16, 0, 0, 0, 16, 4, 24, 16);
		capsule(m, -9, 9, 6, {4, 12, 14}, {11, 22}, 16);
	}
	else if (t == 717 || t == 718)
	{
		int s = t == 717 ? -1 : 1;
		for (int x : {-14, 13})
			m.frustum(x, 14 * s, 1, 0, x, 14 * s, 1, 6, 27);
		extrusion(m, -16, 16, {{9 * s, 3}, {9 * s, 7}, {16 * s, 10}, {16 * s, 3}}, {24, 16, 26},
		          26);
	}
	else if (t == 469 || t == 413)
	{
		extrusion(m, -16, 16,
		          {{-16, 0}, {-16, 16}, {t == 413 ? -12 : -9, 16}, {t == 413 ? 8 : -9, 0}}, {26},
		          24);
	}
	else if (t == 751)
	{
		rings(m, 0, 0, {{15, 0}, {15, 3, 84}, {9, 3, 67}, {8, 7, 24}, {5, 10, 20}, {0, 11, 18}},
		      24);
		for (int x : {-10, 0, 10})
			m.frustum(x, 0, 1.5, 3, x, 0, .4, 16, 84);
	}
	else
	{
		m.frustum(0, 0, 16, 0, 0, 0, 16, 16, {87, 86, 84, 85}, 23);
		for (int s : {-1, 1})
			for (int z : {1, 13})
				m.quad({-16, 16.1 * s, z}, {16, 16.1 * s, z}, {16, 16.1 * s, z + 2},
				       {-16, 16.1 * s, z + 2}, 26);
	}
}

void lantern(Model &m, const Rows &rows)
{
	int h = 16 * rows.size(), shoulder = h - (rows.back()[0] == 884 ? 18 : 8);
	std::vector<Course> profile{{10, 0}};
	for (double z = shoulder % 32; z < shoulder; z += 32)
	{
		if (z > 0)
			profile.push_back({10, z, 22});
		profile.insert(profile.end(), {{12, z, 109}, {12, z + 2, 33}, {10, z + 5, 106}});
	}
	double a = shoulder, b = h;
	profile.insert(
	    profile.end(),
	    {{10, a, 21}, {9, a + 3, 109}, {8, a + 4, 33}, {7, b - 3, 18}, {4, b - 1, 17}, {0, b, 16}});
	rings(m, 0, 0, profile, 24);
	for (int k = 0; k < 4; k++)
		for (int i = 0; i < 8; i++)
			for (int s : {-1, 1})
			{
				auto p = [&](int j, int u)
				{
					double angle = j * pi / 16;
					return rotate(u == 0 ? 5 : 10 + u * cos(angle), s * (u == 6 ? 0 : 3),
					              pow(sin(angle), 3) * (h - 4), k);
				};
				m.quad(p(i, 0), p(i, 5), p(i + 1, 5), p(i + 1, 0), 109);
				m.quad(p(i, 5), p(i, 6), p(i + 1, 6), p(i + 1, 5), s > 0 ? 106 : 108);
			}
}

void gardenStrip(Model &m, bool arch)
{
	auto greenhouse = [&](int y, int h, int r, int color)
	{
		extrusion(m, -16, 16,
		          {{y - r, 0},
		           {y - r, h - 5},
		           {y - r * .75, h - 2},
		           {y, h},
		           {y + r * .75, h - 2},
		           {y + r, h - 5},
		           {y + r, 0}},
		          {108, color, color, color, color, 108}, 26);
		for (double x : {-16.08, 16.08})
			for (int u = y - r + 2; u < y + r - 2; u += 6)
			{
				int right = std::min(u + 5, y + r - 1);
				for (int z = 2; z < h - 6; z += 10)
				{
					int high = std::min(z + 9, h - 6);
					m.quad({x, u, z}, {x, right, z}, {x, right, high}, {x, u, high},
					       x > 0 ? 228 : 229);
				}
			}
	};
	for (int y : {-36, -12, 12, 36})
		greenhouse(y, 24, 12, 106);
	if (arch)
		extrusion(m, -11, 11, {{-64, 0}, {-42, 34}, {-12, 36}, {12, 36}, {42, 34}, {64, 0}}, {151},
		          156);
	greenhouse(0, arch ? 63 : 42, 11, arch ? 151 : 106);
}

void furnaceBank(Model &m, const Rows &rows)
{
	int depth = rows[0].size() / 3, end = 16 * depth;
	extrusion(m, -12, 12, {{12 - end, 0}, {12 - end, 44}, {end - 12, 44}, {end - 12, 0}},
	          {26, 23, 26}, 26);
	for (int j = 0; j < depth; j++)
	{
		if (rows[2][3 * j + 1] != 698 && rows[2][3 * j + 1] != 673)
			continue;
		int y = 16 + 32 * j - end;
		Paint red = [=](double u, double v, double)
		{ return paint(672, u * .10 - 4, (v - y) * .16 + 5, 11); };
		extrusion(m, -25, 25, {{y - 24, 0}, {y - 24, 43}, {y, 43}, {y + 24, 43}, {y + 24, 0}},
		          {87, red, 23, 87}, 27);
		for (int s : {-1, 1})
		{
			auto point = [&](int a, double z)
			{ return Point{s * (25 + 22 * sin(a * pi / 12)), y + 24 * cos(a * pi / 12), z}; };
			auto top = [](int a) { return 21 + 10 * sin(a * pi / 12); };
			for (int i = 0; i < 12; i++)
			{
				m.quad(point(i, 0), point(i + 1, 0), point(i + 1, top(i + 1)), point(i, top(i)),
				       i == 0 || i == 11 ? 27 : 224 + i / 2);
				m.quad(point(i, top(i)), point(i + 1, top(i + 1)), point(i + 1, 43), point(i, 43),
				       87);
				m.quad({s * 25, y, 43.1}, point(i, 43), point(i + 1, 43), {s * 25, y, 43.1}, red);
			}
			m.frustum(34 * s, y - 17, 6, 35, 34 * s, y - 17, 6, 44, 182, 36);
		}
		double rim = rows[3][3 * j + 1] == 675 ? 70 : 64;
		rings(m, 0, y - 8,
		      {{14, 44},
		       {12, 52, 147},
		       {12, rim - 5, 244},
		       {14, rim, 87},
		       {12, rim, 85},
		       {10, 46, 244},
		       {0, 46, 244}},
		      32);
		m.frustum(0, y + 19, 12, 43, 0, y + 19, 12, 51, 87);
		m.frustum(0, y + 19, 14, 51, 0, y + 19, 1, 59, {21, 22, 18, 19}, 17);
		if (j + 3 == depth)
		{
			auto pt = [&](int a, int z)
			{ return Point{6 + 23 * cos(a * pi / 24), y + 22 + 35 * sin(a * pi / 24), z}; };
			for (int i = 0; i < 24; i++)
			{
				m.quad(pt(i, 0), pt(i + 1, 0), pt(i + 1, 23), pt(i, 23), 224 + i / 4);
				m.quad(pt(i, 23), pt(i + 1, 23), pt(i + 1, 42), pt(i, 42), 87);
				m.quad({6, y + 22, 42}, pt(i, 42), pt(i + 1, 42), {6, y + 22, 42}, 23);
			}
		}
		if (j + 3 < depth)
			for (int i = 0; i < 16; i++)
			{
				auto p = [](int a, int v)
				{ return Point{5 * cos(a * pi / 8), v, 48 + 5 * sin(a * pi / 8)}; };
				constexpr int colors[] = {87, 86, 85, 145, 85, 86, 87, 244};
				m.quad(p(i, y + 23), p(i + 1, y + 23), p(i + 1, y + 81), p(i, y + 81),
				       colors[i % 8]);
			}
	}
}

void terminalWing(Model &m, int half)
{
	extrusion(m, -half, half, {{-15, 0}, {-15, 77}, {-13, 80}, {13, 80}, {15, 77}, {15, 0}},
	          {27, 24, 23, 24, 27}, 26);
	for (int x = 96 - half; x < half - 32; x += 128)
	{
		capsule(m, x - 48, x + 48, 12, {80, 88, 93}, {26, 24}, 23);
		for (int a : {x - 38, x, x + 38})
			m.frustum(a, 0, 5, 93, a, 0, 8, 102, 73, 69);
		for (int s : {-1, 1})
		{
			for (int d : {14, 24, 34, 44})
			{
				int u = x + d * s;
				m.quad({u - 3, 15.2, 0}, {u + 3, 15.2, 0}, {u + 3, 15.2, 17 + d * .55},
				       {u - 3, 15.2, 17 + d * .55}, 225);
			}
			for (int z : {54, 57})
				m.quad({x, 15.2, z}, {x + s * 64, 15.2, z}, {x + s * 64, 15.2, z + 3},
				       {x, 15.2, z + 3}, z == 54 ? 73 : 69);
			auto arch = [&](int j, int r)
			{ return Point{x + s * r * cos(j * pi / 16), 16.2, 69 + r * sin(j * pi / 16)}; };
			for (int j = 0; j < 8; j++)
				m.quad(arch(j, 3), arch(j, 10), arch(j + 1, 10), arch(j + 1, 3), 71);
			m.quad({x + s * 3, 16.2, 63}, {x + s * 10, 16.2, 63}, {x + s * 10, 16.2, 69},
			       {x + s * 3, 16.2, 69}, 71);
		}
		m.quad({x - 9, 15.3, 0}, {x + 9, 15.3, 0}, {x + 9, 15.3, 20}, {x - 9, 15.3, 20}, 224);
	}
}
} // namespace

void Builder::rotunda(Model &m, const Rows &rows)
{
	// Only the top four courses of the dome contribute to the sprite projection.
	int slot = domeCount++ * 256;
	std::vector<uint8_t> image(256 * 256);
	for (int z = 0; z < 4; z++)
		for (int i = 0; i < 16; i++)
		{
			int t = rows[rows.size() - 4 + z][i];
			if (!t)
				continue;
			int left = 96 + 32 * (i % 4 - i / 4), top = 16 * (3 - z + i % 4 + i / 4);
			for (int v = 0; v < 49; v++)
				for (int u = 0; u < 65 && left + u < 256; u++)
					if (int c = sprite(t, u, v))
						image[(top + v) * 256 + left + u] = c;
		}
	for (int x = 0; x < 256; x++)
	{
		int last = 0;
		for (int y = 0; y < 256 && !last; y++)
			last = image[y * 256 + x];
		for (int y = 0; y < 256; y++)
		{
			if (image[y * 256 + x])
				last = image[y * 256 + x];
			pixel(slot + x, 1920 + y) = last;
		}
	}
	// The painted cap is offset by 26 pixels from the 4×4 tile square's center.
	constexpr double x = -15, y = 11;
	double extra = (int(rows.size()) - 6) * 16;
	Paint skin = [=](double u, double v, double h)
	{
		return UV{slot + 102 + .94 * (u - x - v + y),
		          1920 + 160 + extra - h + std::abs(u - x + v - y) * .43};
	};
	std::vector<Course> profile{{0, 0},
	                            {49, 0, 87},
	                            {49, 3, 86},
	                            {48, 3, 83},
	                            {48, 18 + extra, 228},
	                            {54, 18 + extra, 158},
	                            {55, 20 + extra, 157},
	                            {55, 38 + extra, 159},
	                            {56, 40 + extra, 156},
	                            {56, 43 + extra, 154},
	                            {52, 43 + extra, 152}};
	for (int i = 1; i <= 24; i++)
		profile.push_back({52 * cos(i * pi / 48), 43 + extra + 37 * sin(i * pi / 48), skin});
	rings(m, x, y, profile, 96);
	auto point = [](double j, double z)
	{ return Point{x + 48.1 * cos(j * pi / 24), y + 48.1 * sin(j * pi / 24), z}; };
	for (int i = 0; i < 48; i++)
		m.quad(point(i, 3), point(i + .44, 3), point(i + .44, 18 + extra), point(i, 18 + extra),
		       i % 2 ? 84 : 86);
	for (double z = 18; z <= 18 + extra; z += 16)
	{
		rings(m, x, y, {{0, z}, {48, z, 86}});
		if (z < 18 + extra)
			rings(m, x, y, {{48, z - 2}, {50, z, 157}, {50, z + 1, 154}, {48, z + 1, 157}});
	}
	for (int k = 0; k < 4; k++)
	{
		auto pt = [&](double u, double v, double h) { return Point{x, y, 0} + rotate(u, v, h, k); };
		if (k)
		{
			for (int s : {-1, 1})
			{
				auto p = [&](double u, double z) { return pt(s * u, 58 - u / 8, z + extra); };
				m.quad(p(0, 8), p(8, 17), p(8, 40), p(0, 47), s > 0 ? 72 : 70);
				m.quad(p(8, 17), pt(s * 8, 46, 17 + extra), pt(s * 8, 46, 40 + extra), p(8, 40),
				       75);
				m.quad(p(0, 8), pt(0, 46, 8 + extra), pt(s * 8, 46, 17 + extra), p(8, 17), 74);
				m.quad(p(0, 47), p(8, 40), pt(s * 8, 50, 40 + extra), pt(0, 50, 47 + extra), 68);
			}
			continue;
		}
		for (int s : {-1, 1})
		{
			double a = s * 6, b = s * 27, h = extra + 41;
			m.quad(pt(a, 56, 0), pt(b * .83, 56, 0), pt(b, 61, h), pt(a, 61, h), 140, .54);
			m.quad(pt(a, 61, h), pt(b, 61, h), pt(b, 46, h), pt(a, 46, h), 68);
			m.quad(pt(a, 38, 0), pt(a, 56, 0), pt(a, 61, h), pt(a, 46, h), 75);
			m.quad(pt(b * .83, 38, 0), pt(b * .83, 56, 0), pt(b, 61, h), pt(b, 46, h), 75);
		}
		auto door = pt(0, 57, 0);
		rings(m, door.x, door.y,
		      {{6, 0},
		       {6, 3, 32},
		       {5, 3, 35},
		       {5, 37 + extra, 9},
		       {6, 37 + extra, 34},
		       {6, 41 + extra, 32},
		       {4, 43 + extra, 33},
		       {0, 43 + extra, 31}},
		      16);
	}
}

void Builder::district(Model &m, const Rows &rows, int t)
{
	switch (t)
	{
		case 824:
			rotunda(m, rows);
			break;
		case 466:
			podium(m, rows);
			break;
		case 481:
		case 483:
		case 489:
		case 491:
			blueVault(m, t);
			break;
		case 889:
		case 887:
		case 885:
			lantern(m, rows);
			break;
		case 393:
		case 397:
			gardenStrip(m, t == 393);
			break;
		case 688:
			furnaceBank(m, rows);
			break;
		case 552:
			terminalWing(m, 16 * rows[0].size());
			break;
		case 516:
		{
			m.frustum(0, -16, 13, 0, 0, -16, 13, 110, {147, 27, 26, 147});
			for (int k = 0; k < 4; k++)
			{
				auto p = [&](int u, int z) { return rotate(u, -13.2, z, k) - Point{0, 16, 0}; };
				m.quad(p(-5, 86), p(5, 86), p(11, 110), p(-11, 110), k % 2 ? 11 : 8);
			}
			m.frustum(0, -16, 15, 110, 0, -16, 16, 112, 147, 23);
			extrusion(m, -10, 10, {{-5, 64}, {-5, 70}, {28, 67}, {28, 65}, {0, 64}},
			          {26, 23, 26, 27}, 26);
			break;
		}
		case 354:
		{
			int offset = rows.size() == 2 ? 16 : 0;
			if (offset)
			{
				extrusion(m, -30, 30, {{-32, 0}, {-32, 10}, {-8, 10}, {0, 5}, {0, 0}},
				          {26, 23, 20, 24}, 26);
				for (int x : {-14, 0, 14})
					m.frustum(x, -10, 2, 10, x, -31, 1, 25, {74, 72, 68, 66}, 68);
			}
			for (int s : {-1, 1})
			{
				Paint ramp = [=](double x, double y, double z)
				{ return paint(s < 0 ? 354 : 355, x - 16 * s, y - offset, z); };
				extrusion(m, 16 * s - 16, 16 * s + 16,
				          {{offset - 16, 0}, {offset - 16, 5}, {offset + 16, 1}, {offset + 16, 0}},
				          {24, ramp, 24}, 26);
			}
			break;
		}
		case 400:
		case 409:
		{
			int h = t == 400 ? 2 : 0;
			extrusion(m, -6, 6, {{-16, h}, {-16, h + 5}, {16, h + 5}, {16, h}}, {26, 23, 26}, 26);
			m.quad({-6, -16, h}, {6, -16, h}, {6, 16, h}, {-6, 16, h}, 27);
			break;
		}
		case 590:
		case 356:
		case 357:
		case 363:
		{
			int h = 16 * rows.size();
			m.frustum(0, 0, 16, 0, 0, 0, 16, h - 2, {87, 86, 84, 85});
			m.frustum(0, 0, 16, h - 2, 0, 0, 16, h, 26, 81);
			if (t == 590)
				for (int z : {0, 16})
					extrusion(m, -16, 16, {{13, z}, {13, z + 12}, {16.2, z + 12}, {16.2, z}},
					          {27, 25, 225}, 26);
			break;
		}
		default:
			landing(m, t);
	}
}
} // namespace OpenApoc::City3D
