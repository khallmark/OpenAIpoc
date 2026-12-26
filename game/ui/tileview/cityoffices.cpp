#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
namespace
{
void rooftop(Model &m, int t, Facade f)
{
	if (t == 160)
	{
		m.frustum(0, 0, 16, 0, 0, 0, 16, 3, f.walls, f.front);
		for (int k = 0; k < 4; k++)
		{
			auto p = [&](double x, double y, double z) { return rotate(x, y, z, k); };
			m.quad(p(-16, -16, 3), p(16, -16, 3), p(15, -15, 4), p(-15, -15, 4), 107);
			m.quad(p(-15, -15, 4), p(15, -15, 4), p(14, -14, 3), p(-14, -14, 3), 108);
		}
	}
	else if (t == 896)
	{
		m.frustum(0, 0, 15, 0, 0, 0, 15, 5, f.walls);
		m.frustum(0, 0, 16, 5, 0, 0, 16, 6, f.walls);
		m.frustum(0, 0, 16, 6, 0, 0, 0, 10, f.front);
	}
	else if (t == 900)
	{
		m.frustum(0, 0, 16, 0, 0, 0, 16, 4, f.walls, 122);
		m.frustum(0, 0, 13, 4, 0, 0, 13, 13, f.walls, 121);
		for (int k = 0; k < 4; k++)
		{
			auto p = turn(10, 10, k);
			double x = p.x, y = p.y;
			auto bay = [&](double a, double b, double h)
			{
				auto q = turn(a, b, -k);
				return f.front.project(q.x, q.y, h);
			};
			m.frustum(x, y, 5.7, 4, x, y, 5.7, 10, bay);
			m.frustum(x, y, 5.7, 10, x, y, 4.7, 13, bay);
			m.frustum(x, y, 4.7, 13, x, y, 3, 14.5, bay, 121);
		}
	}
	else if (t == 899)
	{
		UV edge[] = {{-9, -16}, {9, -16}, {16, -9}};
		for (int k = 0; k < 4; k++)
			for (int i = 0; i < 2; i++)
			{
				auto p = [&](int j, int z) { return rotate(edge[j].x, edge[j].y, z, k); };
				m.quad(p(i, 0), p(i + 1, 0), p(i + 1, 16), p(i, 16), f.walls[k]);
				m.quad({0, 0, 16}, p(i, 16), p(i + 1, 16), {0, 0, 16}, f.front);
			}
	}
	else
	{
		std::vector<UV> profile;
		if (t == 144)
			profile = {{0, 16}, {5, 15.5}, {9, 14}, {12, 11.5}, {14, 8}, {14, 4}, {16, 4}};
		else if (t == 145)
			profile = {{0, 12}, {2, 11}, {3, 9}, {13, 4}, {16, 4}};
		else
			profile = {{0, 16}, {2, 15}, {9, 8}, {16, 6}};
		std::vector<UV> full;
		for (int i = int(profile.size()) - 1; i > 0; i--)
			full.push_back({-profile[i].x, profile[i].y});
		full.insert(full.end(), profile.begin(), profile.end());
		pitched(m, full, 16, f);
	}
}

void gallery(Model &m, int t)
{
	constexpr int ids[] = {911, 909, 925, 913, 912, 910, 924, 926, 916, 914, 928, 918,
	                       917, 915, 927, 929, 921, 919, 931, 923, 922, 920, 930, 932};
	int index = std::find(std::begin(ids), std::end(ids), t) - ids, k = index % 4;
	bool corner = index % 8 < 4, cap = index < 8, plinth = index >= 16;
	int steps = corner ? 24 : 3;
	std::vector<UV> profile;
	if (cap)
		for (int i = 0; i <= 16; i++)
			profile.push_back({32 * sin(i * pi / 32), 2 + 14 * cos(i * pi / 32)});
	else if (plinth)
		profile = {{0, 16}, {32, 16}, {32, 14}, {31, 13}, {31, 3}, {32, 2}};
	else
		profile = {{0, 16}, {27, 16}, {30, 15.6}, {31.5, 14.4}, {32, 12}, {32, 2}};
	profile.push_back({32, 0});
	int lit[][16] = {
	    {225, 226, 226, 225, 226},
	    {225, 225, 225, 225, 225, 225, 224, 224, 226, 226, 225, 225, 224, 225, 226, 226}};
	int shade[][16] = {
	    {225, 226, 227, 228, 229},
	    {225, 226, 226, 227, 228, 228, 229, 229, 229, 228, 227, 226, 226, 227, 228, 229}};
	auto point = [&](int i, UV p)
	{
		double a = i * pi / (2 * steps);
		int ys[] = {-16, -14, 14, 16};
		return corner ? Point{p.x * cos(a) - 16, p.x * sin(a) - 16, p.y}
		              : Point{p.x - 16, ys[i], p.y};
	};
	for (int i = 0; i < steps; i++)
	{
		double angle = ((corner ? (i + .5) / steps : 0) + k) * pi / 2;
		double dark = clamp(.5 + .55 * (cos(angle) - sin(angle)), 0., 1.);
		auto band = [&](int lo, int hi) { return int(round(lo + (hi - lo) * dark)); };
		for (size_t j = 1; j < profile.size(); j++)
		{
			auto a = profile[j - 1], b = profile[j];
			bool frame = i == 0 || i == steps - 1 || (cap && (j == 1 || j == 16));
			m.quad(point(i, a), point(i + 1, a), point(i + 1, b), point(i, b),
			       plinth     ? (j == 4 && !frame ? band(225, 229) : band(67, 70))
			       : b.y == 0 ? band(70, 74)
			       : frame    ? band(68, 69)
			                  : band(lit[cap][j - 1], shade[cap][j - 1]));
		}
	}
	for (int i : {0, steps})
		for (size_t j = 1; j < profile.size(); j++)
		{
			auto a = profile[j - 1], b = profile[j];
			m.quad(point(i, a), point(i, b), point(i, {b.x, 0}), point(i, {a.x, 0}), i ? 69 : 75);
		}
	for (auto &q : m.quads)
		for (auto &p : q.points)
			p = rotate(p.x, p.y, p.z, k);
}

void storey(Model &m, int t)
{
	bool roof = t == 141 || t == 151 || t == 153 || t == 158 || t == 164 || t == 167 ||
	            (t >= 890 && t <= 892) || t == 898 || (t >= 901 && t <= 903) || t == 907;
	using Span = std::array<int, 3>;
	auto [low, high, width] = t == 140   ? Span{0, 16, 6}
	                          : t == 158 ? Span{4, 14, 15}
	                          : t == 901 ? Span{4, 14, 13}
	                          : t == 141 ? Span{0, 15, 2}
	                          : t == 907 ? Span{0, 10, 15}
	                          : t == 908 ? Span{6, 16, 15}
	                                     : Span{2, 14, 14};
	for (int k = 0; k < 4; k++)
	{
		auto p = [&](double u, double r, double h) { return rotate(u, -r, h, k); };
		auto side = elevation(t, k);
		auto face = [&](int a, int b, int z, int Z, double r)
		{ m.quad(p(a, r, z), p(b, r, z), p(b, r, Z), p(a, r, Z), side); };
		if (low)
			face(-16, 16, 0, low, 16);
		if (high < 16)
			face(-16, 16, high, 16, 16);
		face(-width, width, low, high, 14.8);
		for (int s : {-1, 1})
		{
			int u = s * width;
			face(u, 16 * s, low, high, 16);
			m.quad(p(u, 16, low), p(u, 14.8, low), p(u, 14.8, high), p(u, 16, high),
			       t >= 898 ? 159 : 75);
		}
		for (int z : {low, high})
			if (z > 0 && z < 16)
				m.quad(p(-width, 16, z), p(width, 16, z), p(width, 14.8, z), p(-width, 14.8, z),
				       z == high ? 87 : side);
	}
	if (roof)
		m.quad({-16, -16, 16}, {16, -16, 16}, {16, 16, 16}, {-16, 16, 16},
		       [=](double x, double y, double z) { return paint(t, x, y, z); });
}

void officeBase(Model &m, int t)
{
	int top = t == 162 ? 9 : 16;
	m.frustum(0, 0, 11, 0, 0, 0, 11, top, {229, 229, 225, 225}, 75);
	for (int k = 0; k < 4; k++)
	{
		auto p = turn(12, 12, k);
		m.frustum(p.x, p.y, 4, 0, p.x, p.y, 4, top, {74, 75, 178, 179}, 72);
	}
	if (t == 162)
		m.frustum(0, 0, 16, 9, 0, 0, 16, 16, walls(t), 71);
}

void cornerOffice(Model &m, int t)
{
	bool rounded = t == 161;
	int half = rounded ? 8 : 10, steps = rounded ? 6 : 1;
	constexpr int colors[] = {107, 109, 122};
	for (int k = 0; k < 4; k++)
	{
		auto p = [&](UV v, int z) { return rotate(v.x, v.y, z, k); };
		UV a{-half, -16};
		for (int j = 0; j <= steps; j++)
		{
			double angle = j * pi / (2 * steps);
			UV b{half + (16 - half) * sin(angle), -half - (16 - half) * cos(angle)};
			m.quad(p(a, 0), p(b, 0), p(b, 16), p(a, 16),
			       j == 0    ? elevation(t, k)
			       : rounded ? colors[(j - 1) % 3]
			                 : 73);
			m.quad({0, 0, 16}, p(a, 16), p(b, 16), {0, 0, 16}, rounded ? 106 : 71);
			a = b;
		}
	}
}

void trestle(Model &m, int t)
{
	for (int x : {-9, 9})
		for (int y : {-9, 9})
		{
			if (t == 904)
				m.frustum(x, y, 4, 0, x, y, 5, 15, {123, 123, 176, 119});
			else
			{
				Sides foot{159, 123, 93, 94};
				for (int d : {-1, 1})
				{
					m.frustum(x + d * 4, y, 2.6, 0, x + d, y, 2, 15, foot);
					m.frustum(x, y + d * 4, 2.6, 0, x, y + d, 2, 15, foot);
				}
				m.frustum(x, y, 3.5, 14, x, y, 4, 16, foot, 119);
			}
		}
	if (t == 904)
		m.frustum(0, 0, 16, 15, 0, 0, 16, 16, 159, 95);
	else if (t == 906)
		m.frustum(0, 0, 3, 0, 0, 0, 3, 16, {147, 229, 225, 159}, 147);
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
		auto a = turn(14, 14, k);
		m.frustum(a.x, a.y, 2, 0, a.x, a.y, 2, h, {27, 27, 25, 25});
		auto p = [&](double u, int z) { return rotate(u, -13.1, z, k); };
		for (int u : {-9, -3, 3, 9})
			m.quad(p(u - .6, 0), p(u + .6, 0), p(u + .6, h), p(u - .6, h), k == 2 ? 173 : 122);
	}
}

void piers(Model &m, int t)
{
	if (t == 156 || t == 157)
	{
		extrusion(m, -16, 16, {{-16, 0}, {-16, 16}, {-9, 16}, {-9, 0}}, {75, 74, 73}, 74);
		extrusion(m, -16, -9, {{-9, 0}, {-9, 16}, {16, 16}, {16, 0}}, {75, 74, 73}, 74);
	}
	else
	{
		if (t == 147)
			m.frustum(0, 0, 16, 0, 0, 0, 12, 4, 73, 69);
		m.frustum(0, 0, 9, t == 147 ? 4 : 0, 0, 0, 8, 16, {228, 228, 224, 225}, 82);
	}
	for (int k = 0; k < 4; k++)
	{
		auto p = turn(12, 12, k);
		m.frustum(p.x, p.y, 3.6, 0, p.x, p.y, 3.6, 13, {75, 74, 72, 73});
		m.frustum(p.x, p.y, 3.6, 13, p.x, p.y, 4, 16, 72, 69);
	}
	if (t == 146 || t == 156)
		m.frustum(0, 0, 16, 15, 0, 0, 16, 16, 83, 84);
}
} // namespace

void Builder::office(Model &m, int t)
{
	if (t >= 909)
		gallery(m, t);
	else if (t == 144 || t == 145 || t == 160 || t == 896 || t == 897 || t == 899 || t == 900)
		rooftop(m, t, {stack({t}), 32, 32});
	else if (t == 146 || t == 147 || t == 156 || t == 157)
		piers(m, t);
	else if (t == 143 || t == 161)
		cornerOffice(m, t);
	else if (t == 155 || t == 162 || t == 163 || t == 168)
		officeBase(m, t);
	else if (t >= 904 && t <= 906)
		trestle(m, t);
	else if (t >= 134 && t <= 139)
		storefront(m, t);
	else
		storey(m, t);
}
} // namespace OpenApoc::City3D
