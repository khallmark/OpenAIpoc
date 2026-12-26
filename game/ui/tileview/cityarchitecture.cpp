#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
UV paint(int t, double x, double y, double z)
{
	return tileUV(t, 32 + x - y, 32 + (x + y) * .5 - z);
}
// Flatten the projection onto the two intact elevations, behind the piers.
Paint elevation(int t, int k)
{
	return [=](double x, double y, double z)
	{
		double u = clamp(turn(x, y, -k).x, -15.5, 15.5), h = clamp(z, 1., 15.5);
		return k % 2 ? paint(t, 16, u, h) : paint(t, -u, 16, h);
	};
}
Sides walls(int t) { return {elevation(t, 0), elevation(t, 1), elevation(t, 2), elevation(t, 3)}; }

void pitched(Model &m, const std::vector<UV> &profile, int depth, const Facade &f)
{
	for (size_t i = 1; i < profile.size(); i++)
	{
		double x = profile[i - 1].x, z = profile[i - 1].y, X = profile[i].x, Z = profile[i].y;
		m.quad({x, -depth, z}, {X, -depth, Z}, {X, depth, Z}, {x, depth, z},
		       x < 0 ? f.back : f.front, x < 0 ? 1.06 : 1);
		for (int y : {-depth, depth})
			m.quad({x, y, 0}, {X, y, 0}, {X, y, Z}, {x, y, z}, y > 0 ? f.front : f.back,
			       y > 0 ? 1 : .87);
	}
	for (auto a : {profile.front(), profile.back()})
		m.quad({a.x, -depth, 0}, {a.x, depth, 0}, {a.x, depth, a.y}, {a.x, -depth, a.y},
		       a.x > 0 ? f.front : f.back, a.x > 0 ? 1 : 1.08);
}

// Sweep a roof profile in the YZ plane and close off both ends.
void extrusion(Model &m, double x, double X, const std::vector<UV> &profile,
               const std::vector<Paint> &skin, Paint end)
{
	double base = profile.front().y;
	for (size_t i = 1; i < profile.size(); i++)
	{
		double y = profile[i - 1].x, z = profile[i - 1].y, Y = profile[i].x, Z = profile[i].y;
		m.quad({x, y, z}, {X, y, z}, {X, Y, Z}, {x, Y, Z},
		       skin.size() == 1 ? skin[0] : skin[i - 1]);
		if (y != Y)
			for (double a : {x, X})
				m.quad({a, y, base}, {a, Y, base}, {a, Y, Z}, {a, y, z}, end);
	}
}

void capsule(Model &m, double l, double r, double radius, const std::vector<double> &profile,
             const std::vector<int> &colors, int top)
{
	std::vector<UV> ring;
	for (int s : {-1, 1})
		for (int i = 0; i <= 12; i++)
		{
			double a = pi * i / 12;
			ring.push_back({(s > 0 ? r : l) + s * radius * sin(a), -s * radius * cos(a)});
		}
	for (size_t i = 0; i < ring.size(); i++)
	{
		auto a = ring[i], b = ring[(i + 1) % ring.size()];
		double z = profile.back();
		for (size_t j = 1; j < profile.size(); j++)
			m.quad({a, profile[j - 1]}, {b, profile[j - 1]}, {b, profile[j]}, {a, profile[j]},
			       colors[j - 1]);
		m.quad({(l + r) / 2, 0, z}, {a, z}, {b, z}, {(l + r) / 2, 0, z}, top);
	}
}

} // namespace OpenApoc::City3D
