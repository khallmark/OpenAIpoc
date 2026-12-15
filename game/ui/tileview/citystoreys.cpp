#include "game/ui/tileview/citymodel.h"

namespace OpenApoc::City3D
{
namespace
{
// Recesses sample the intact facade at the edge of the tile, not the rubble on top.
Paint elevation(int t, int k)
{
	return [=](double x, double y, double z)
	{
		double u = clamp(turn(x, y, -k).x, -15.5, 15.5), h = clamp(z, 1., 15.5);
		return k % 2 ? tileUV(t, 48 - u, 40 + u / 2 - h) : tileUV(t, 16 - u, 40 - u / 2 - h);
	};
}
void fortress(Model &m, int t, const Sides &walls)
{
	if (t == 203 || t == 208)
	{
		bool gate = t == 208;
		int beam = gate ? 11 : 12, w = gate ? 10 : 9;
		m.frustum(0, 0, w, 0, 0, 0, w, beam, gate ? 244 : 147);
		for (int k = 0; k < 4; k++)
		{
			auto pier = [&](double u, double r)
			{
				auto p = turn(u, -16 + r, k);
				m.frustum(p.x, p.y, r, 0, p.x, p.y, r, beam, walls);
			};
			pier(12.5, 3.5);
			if (!gate)
				pier(0, 3);
			auto p = [&](int u, int r, int z) { return rotate(u, -r, z, k); };
			if (gate)
				m.quad(p(-9, 10, 3), p(9, 10, 3), p(9, 16, 3), p(-9, 16, 3), 86);
			m.quad(p(-16, 16, beam), p(16, 16, beam), p(16, 16, 16), p(-16, 16, 16), walls[k]);
			m.quad(p(-16, 16, beam), p(16, 16, beam), p(9, 9, beam), p(-9, 9, beam), 87);
		}
	}
	else if (t == 204)
	{
		// The two courses repeat every eight rows. Keep painted glass off the ribs and sills.
		for (int z : {0, 8})
		{
			m.frustum(0, 0, 16, z, 0, 0, 16, z + 1, 87);
			m.frustum(0, 0, 16, z + 1, 0, 0, 16, z + 3, walls);
			m.frustum(0, 0, 16, z + 3, 0, 0, 15, z + 4, {147, 146, 85, 147}, 86);
			m.frustum(0, 0, 14, z + 4, 0, 0, 14, z + 8, 111);
			for (int k = 0; k < 4; k++)
			{
				auto p = [&](int u, int r, int h) { return rotate(u, -r, z + h, k); };
				if (!z)
					m.quad(p(-16, 16, 8), p(16, 16, 8), p(14, 14, 8), p(-14, 14, 8), 87);
				for (int i = -12; i <= 12; i += 4)
				{
					int a = i == -12 ? -15 : i - 1, b = i == 12 ? 15 : i + 1;
					m.quad(p(a, 15, 4), p(b, 15, 4), p(b, 15, 8), p(a, 15, 8), k % 2 ? 147 : 27);
					for (int u : {a, b})
						if (std::abs(u) < 15)
							m.quad(p(u, 14, 4), p(u, 15, 4), p(u, 15, 8), p(u, 14, 8), 87);
				}
			}
		}
	}
	else
		for (int z : {0, 8})
		{
			m.frustum(0, 0, 16, z, 0, 0, 15.35, z + .8, walls);
			m.frustum(0, 0, 15.35, z + .8, 0, 0, 15.35, z + 7.4, walls);
			m.frustum(0, 0, 15.35, z + 7.4, 0, 0, 16, z + 8, walls);
		}
	m.quad({-16, -16, 16}, {16, -16, 16}, {16, 16, 16}, {-16, 16, 16}, 86);
}
void serviceRoof(Model &m, int t)
{
	auto paint = tilePaint(t);
	m.frustum(0, 0, 16, 0, 0, 0, 16, 3, 85, paint);
	if (t == 205)
	{
		m.frustum(0, 0, 9, 3, 0, 0, 9, 13, {147, 87, 27, 146});
		m.frustum(0, 0, 9, 13, 0, 0, 12, 15, 26, paint);
		for (double y : {-9.1, 9.1})
			m.quad({-4, y, 6}, {4, y, 6}, {4, y, 10}, {-4, y, 10}, 107);
	}
	else if (t == 207)
	{
		m.frustum(0, 0, 9, 3, 0, 0, 9, 9, {147, 87, 27, 146});
		Paint back = [&](double x, double y, double z) { return paint.project(-x, -y, z); };
		for (int s : {-1, 1})
		{
			m.quad({0, -12, 16}, {0, 12, 16}, {s * 12, 12, 8}, {s * 12, -12, 8},
			       s > 0 ? paint : back);
			for (int y : {-9, 9})
				m.quad({0, y, 9}, {s * 9, y, 9}, {s * 9, y, 10}, {0, y, 16}, 146);
		}
	}
	else
	{
		auto p = [&](int s, int j)
		{ return rotate(s, 6 * cos(j * pi / 10), 3 + 5 * sin(j * pi / 10), 202 - t); };
		Paint back = [&](double x, double y, double z) { return paint.project(-x, -y, z); };
		for (int j = 0; j < 10; j++)
		{
			m.quad(p(-10, j), p(10, j), p(10, j + 1), p(-10, j + 1),
			       (j < 5) == (t == 202) ? paint : back);
			for (int s : {-10, 10})
			{
				auto center = rotate(s, 0, 3, 202 - t);
				m.quad(center, p(s, j), p(s, j + 1), center, 86);
			}
		}
	}
}
void cornerOffice(Model &m, int t, const Sides &walls)
{
	bool round = t == 161;
	int half = round ? 8 : 10, steps = round ? 6 : 1;
	int glass[] = {107, 109, 122, 107, 109, 122};
	for (int k = 0; k < 4; k++)
	{
		Point a = rotate(-half, -16, 0, k), up{0, 0, 16};
		for (int j = 0; j <= steps; j++)
		{
			double angle = j * pi / (2 * steps);
			auto b =
			    rotate(half + (16 - half) * sin(angle), -half - (16 - half) * cos(angle), 0, k);
			m.quad(a, b, b + up, a + up, j == 0 ? walls[k] : round ? glass[j - 1] : 73);
			m.quad(up, a + up, b + up, up, round ? 106 : 71);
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
} // namespace

void Builder::storey(Model &m, int t)
{
	Sides walls{elevation(t, 0), elevation(t, 1), elevation(t, 2), elevation(t, 3)};
	if (t == 201 || t == 202 || t == 205 || t == 207)
		return serviceRoof(m, t);
	if (t >= 197 && t <= 208)
		return fortress(m, t, walls);
	if (t == 143 || t == 161)
		return cornerOffice(m, t, walls);
	if (t >= 904 && t <= 906)
		return trestle(m, t);
	if (t == 155 || t == 162 || t == 163 || t == 168)
	{
		int top = t == 162 ? 9 : 16;
		m.frustum(0, 0, 11, 0, 0, 0, 11, top, {229, 229, 225, 225}, 75);
		for (int k = 0; k < 4; k++)
		{
			auto p = turn(12, 12, k);
			m.frustum(p.x, p.y, 4, 0, p.x, p.y, 4, top, {74, 75, 178, 179}, 72);
		}
		if (t == 162)
			m.frustum(0, 0, 16, 9, 0, 0, 16, 16, walls, 71);
		return;
	}
	// Window sill, lintel and half-width of the recessed glass.
	using Window = std::array<int, 3>;
	auto [low, high, width] = t == 140   ? Window{0, 16, 6}
	                          : t == 158 ? Window{4, 14, 15}
	                          : t == 901 ? Window{4, 14, 13}
	                          : t == 141 ? Window{0, 15, 2}
	                          : t == 907 ? Window{0, 10, 15}
	                          : t == 908 ? Window{6, 16, 15}
	                                     : Window{2, 14, 14};
	for (int k = 0; k < 4; k++)
	{
		auto p = [&](int u, double r, int h) { return rotate(u, -r, h, k); };
		auto face = [&](int a, int b, int z, int Z, double r)
		{ m.quad(p(a, r, z), p(b, r, z), p(b, r, Z), p(a, r, Z), walls[k]); };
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
				       z == high ? 87 : walls[k]);
	}
	if (t == 141 || t == 153 || t == 158 || t == 164 || t == 167 || t == 898 || t == 901 ||
	    t == 907)
		m.quad({-16, -16, 16}, {16, -16, 16}, {16, 16, 16}, {-16, 16, 16}, tilePaint(t));
}
} // namespace OpenApoc::City3D
