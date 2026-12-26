#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
namespace
{
void serviceRoof(Model &m, int t)
{
	Paint front = [=](double x, double y, double z) { return paint(t, x, y, z); };
	Paint back = [=](double x, double y, double z) { return paint(t, -x, -y, z); };
	m.frustum(0, 0, 16, 0, 0, 0, 16, 3, 85, front);
	if (t == 205)
	{
		m.frustum(0, 0, 9, 3, 0, 0, 9, 13, {147, 87, 27, 146});
		m.frustum(0, 0, 9, 13, 0, 0, 12, 15, 26, front);
		for (double y : {-9.1, 9.1})
			m.quad({-4, y, 6}, {4, y, 6}, {4, y, 10}, {-4, y, 10}, 107);
	}
	else if (t == 207)
	{
		m.frustum(0, 0, 9, 3, 0, 0, 9, 9, {147, 87, 27, 146});
		for (int s : {-1, 1})
		{
			m.quad({0, -12, 16}, {0, 12, 16}, {s * 12, 12, 8}, {s * 12, -12, 8},
			       s > 0 ? front : back);
			for (int y : {-9, 9})
				m.quad({0, y, 9}, {s * 9, y, 9}, {s * 9, y, 10}, {0, y, 16}, 146);
		}
	}
	else
	{
		auto p = [&](int s, int j)
		{ return rotate(s, 6 * cos(j * pi / 10), 3 + 5 * sin(j * pi / 10), 202 - t); };
		for (int j = 0; j < 10; j++)
		{
			m.quad(p(-10, j), p(10, j), p(10, j + 1), p(-10, j + 1),
			       (j < 5) == (t == 202) ? front : back);
			for (int s : {-10, 10})
			{
				auto center = rotate(s, 0, 3, 202 - t);
				m.quad(center, p(s, j), p(s, j + 1), center, 86);
			}
		}
	}
}

void louvers(Model &m, const Facade &f)
{
	m.frustum(0, 0, 16, 0, 0, 0, 16, 3, f.walls,
	          [&](double x, double y, double) { return f.front.project(x, y, 3); });
	double profile[][2] = {{-10, 3}, {-10, 10}, {-9, 14}, {-7, 16}, {-4, 16},
	                       {0, 14},  {3, 10},   {4, 7},   {4, 3}};
	int color[] = {0, 87, 85, 84, 193, 194, 195, 146, 147};
	for (int y : {-10, 0, 10})
		for (int i = 1; i < 9; i++)
		{
			auto [x, z] = profile[i - 1];
			auto [X, Z] = profile[i];
			m.quad({x, y - 2, z}, {x, y + 2, z}, {X, y + 2, Z}, {X, y - 2, Z}, color[i]);
			for (int d : {-2, 2})
				m.quad({x, y + d, 3}, {X, y + d, 3}, {X, y + d, Z}, {x, y + d, z}, d > 0 ? 85 : 87);
		}
}

void bandedTower(Model &m, int t)
{
	int h = t == 195 ? 8 : 16;
	Paint top = 84;
	if (t == 195)
		top = [=](double x, double y, double z) { return paint(t, x, y, z); };
	for (int k = 0; k < 4; k++)
	{
		auto point = [&](int i, double r, double z)
		{
			double a = i * pi / 12;
			return rotate(i < 0 ? -9 : 9 + (r - 9) * sin(a), i < 0 ? -r : -9 - (r - 9) * cos(a), z,
			              k);
		};
		Course levels[] = {{15, 0},     {15, 1, 87}, {16, 2, 84}, {16, 6, elevation(t, k)},
		                   {15, 7, 83}, {15, 8, 85}};
		for (int i = -1; i < 6; i++)
		{
			for (int z = 0; z < h; z += 8)
				for (int j = 1; j < 6; j++)
				{
					const auto &a = levels[j - 1], &b = levels[j];
					m.quad(point(i, a.radius, z + a.height), point(i + 1, a.radius, z + a.height),
					       point(i + 1, b.radius, z + b.height), point(i, b.radius, z + b.height),
					       b.finish);
				}
			m.quad({0, 0, h}, point(i, 15, h), point(i + 1, 15, h), {0, 0, h}, top);
		}
	}
}
} // namespace

void Builder::slum(Model &m, int t)
{
	if (t == 195 || t == 196)
		bandedTower(m, t);
	else if (t == 206)
		louvers(m, {stack({t}), 32, 32});
	else if (t == 201 || t == 202 || t == 205 || t == 207)
		serviceRoof(m, t);
	else
		m = *authored("fortress-" + std::to_string(t),
		              {{"tile", [t](double u, double v) { return tileUV(t, u, v); }}});
}
} // namespace OpenApoc::City3D
