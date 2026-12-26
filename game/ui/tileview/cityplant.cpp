#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
void Builder::twinPlant(Model &m, const Rows &rows)
{
	// The connecting span repeats. Always use one section for the composite.
	int length = rows[0].size() / 3, extra = 16 * (length - 7);
	Rows padded;
	for (auto &row : rows)
	{
		auto &r = padded.emplace_back();
		for (int j : {0, 1, 2, 3, length - 3, length - 2, length - 1})
			r.insert(r.end(), {row[j * 3], row[j * 3 + 1], row[j * 3 + 2], 0, 0, 0, 0});
	}
	auto view = composite(padded, 7);
	// Retain intact roof paint. Behind a stack try the opposite wing, then
	// repeat a contiguous patch from the same material if both are obscured.
	auto sample = [&](int u, int v) -> uint8_t & { return pixel(view.x + u, view.y + v); };
	for (int v = 0; v < 76; v++)
		for (int u = 292; u < view.w; u++)
		{
			auto wing = [&](int dv, int min, int max, int patch)
			{
				int du = u - 370, front = sample(127 + du, 132 + dv),
				    back = sample(208 - du, 91 - dv);
				return front >= min && front <= max ? front
				       : back >= min && back <= max ? back
				                                    : patch;
			};
			sample(u, v) = wing(v - 30, 176, 181, sample(78 + u % 21, 118 + v % 6));
			sample(u, v + 76) = wing(v - 39, 21, 26, sample(145 + u % 24, 80 + v % 11));
			sample(u, v + 152) = sample(246 + u % 24, 122 + v % 12);
			sample(u, v + 228) = sample(217 + u % 18, 121 + v % 12);
		}
	// The two partly visible caps border a painted wall shadow and the pipe.
	// Use roof metal for their gutters instead: those occluders are real geometry.
	for (int top : {90, 124})
		for (int v = top; v < top + 17; v++)
			for (int u = 156; u < 180; u++)
			{
				auto &c = pixel(view.x + u, view.y + v);
				if ((c < 224 || c > 229) && (c < 21 || c > 27))
					c = sample(217 + u % 18, 121 + v % 12);
			}
	// Slide the wings apart. Only the connecting span and its projection grow.
	for (int s : {1, -1})
	{
		auto wing = authored(s > 0 ? "plant-front" : "plant-back", {{"view", view}});
		for (auto &q : wing->quads)
		{
			for (auto &p : q.points)
				p.y += s * extra;
			m.quads.push_back(q);
		}
	}
	auto link = authored(
	    "plant-link",
	    {{"wall", [=](double u, double v) { return view(u + (u > 370 ? extra : -extra), v); }},
	     {"roof", [=](double u, double v)
	      { return u > 370 ? view(u + extra, v - extra / 2) : view(u - extra, v + extra / 2); }}});
	for (auto &q : link->quads)
	{
		for (auto &p : q.points)
			p.y += p.y > 0 ? extra : -extra;
		m.quads.push_back(q);
	}
}
} // namespace OpenApoc::City3D
