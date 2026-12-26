#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
void Builder::crossTower(Model &m, const Rows &rows)
{
	m = *authored("hospital", {{"view", composite(rows, 3)}});
}

sp<Model> Builder::house(bool tall)
{
	return authored(tall ? "house-tall" : "house",
	                {{"view", stack({908, 907})}, {"cap", stack({896})}});
}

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
		m = *authored(compact ? "broadcast-short" : "broadcast", {{"view", composite(padded, 3)}});
		return;
	}
	if (type == 706)
	{
		Rows padded;
		for (auto &r : rows)
			padded.push_back({r[0], 0, r[1], 0});
		m = *authored("cooling-stack", {{"view", composite(padded, 2)}});
		return;
	}
	if (type == 889)
	{
		m = *authored("green-spire", {{"view", composite(rows)}});
		return;
	}
	m = *authored(type == 656 ? "glass-spire-" + std::to_string(rows.size()) : "gold-spire",
	              {{"view", composite(rows, 2)}});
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
			// The projected ends of the three-bay source occupy columns 0..64 and 96..160.
			auto sheet = composite(padded, n);
			m = *authored("warehouse", {{"view", [=](double u, double v) {
				                             return u > 64 ? sheet(u + 32 * (n - 3), v)
				                                           : sheet(u, v + 16 * (n - 3));
			                             }}});
			for (auto &q : m.quads)
				for (auto &p : q.points)
					p.y *= n / 3.;
			break;
		}
		case 234:
			m = *authored("skylights", {{"view", composite(rows, 2)}});
			break;
		case 268:
			m = *authored("white-hall-" + std::to_string(rows.size()));
			break;
		case 281:
			m = *authored("stepped-hall", {{"view", composite(rows, 3)}});
			break;
		case 301:
			m = *authored("small-hangar", {{"view", composite(rows, 3)}});
			break;
		case 782:
			m = *authored("large-hangar", {{"view", composite(rows, 4)}});
			break;
		case 350:
			m = *authored(rows[0].size() == 8 ? "terminal-short" : "terminal",
			              {{"view", composite(rows, 4)}});
			break;
		case 639:
		case 654:
		{
			Pictures pictures;
			if (type == 654)
				pictures["view"] = composite(rows, 2);
			pictures[type == 639 ? "view" : "canopy"] =
			    composite({{634, 633, 632}, {639, 638, 636}}, 3);
			m = *authored(type == 639 ? "glass-base" : "glass-plinth", pictures);
			break;
		}
		case 655:
			m = *authored("roof-slats-655");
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
// Keep the parts in one model for cladding, picking and destruction.
void append(Model &m, const sp<Model> &part, Point offset = {0, 0, 0}, double scaleX = 1)
{
	for (auto q : part->quads)
	{
		for (auto &p : q.points)
		{
			p.x *= scaleX;
			p += offset;
		}
		m.quads.push_back(q);
	}
}

void sunBeds(Model &m, const Rows &rows)
{
	const auto &base = rows.front();
	int n = std::find(base.begin(), base.end(), 248) - std::find(base.begin(), base.end(), 246) + 1;
	int w = 16 * n, d = 16 * (int(base.size()) / n);
	bool posts = base.front() == 364;
	// Move the two ends apart. The slopes and lobes keep their size.
	auto wide = [&](const char *name)
	{
		auto part = authored(name);
		for (auto &q : part->quads)
			for (auto &p : q.points)
				p.x += p.x < 0 ? 32 - w : w - 32;
		return part;
	};
	m = *wide(posts ? "bed-long" : "bed-short");
	// The front edge stays with the domes. The back wall moves.
	for (auto &q : m.quads)
		for (auto &p : q.points)
			p.y += p.y < -79 ? 96 - d : d;
	auto divider = authored("bed-divider");
	for (int x = 32 - w; x < w; x += 32)
		append(m, divider, {x, d, 0});
	append(m, wide("bed-rails"), {0, d, 0});
	auto dome = authored("bed-dome");
	for (int x = 16 - w; x < w; x += 32)
		for (int y : {d - 40, d - 16})
			append(m, dome, {x, y, 0});
	auto roof = wide("bed-roof"), rib = authored("bed-rib");
	for (int y = -d + (posts ? 24 : 8); y <= d - 56; y += 32)
	{
		append(m, roof, {0, y, 0});
		for (double x = 18 - w; x <= w - 19; x += 5.4)
			append(m, rib, {x, y, 0});
	}
	if (posts)
		for (int x : {7 - w, w - 7})
			append(m, authored("bed-post"), {x, 18 - d, 0});
}

void works(Model &m, int extra)
{
	m = *authored("works-crown");
	for (int z = 0; z < extra; z += 16)
		append(m, authored("works-floor"), {0, 0, 98 + z});
	append(m, authored("works-base"));
	append(m, authored("works-pipe"), {0, 0, extra});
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
	// The pictures have two atlas texels for each of the sprite's, and a border.
	auto fine = [](Sheet view)
	{ return [view](double u, double v) { return view(2 + 2 * u, 2 + 2 * v); }; };
	m = *authored("port-terminal",
	              {{"crown", fine(crown)}, {"doors", fine(doors)}, {"letters", fine(letters)}});
	for (int s : {-1, 1})
		append(m, *authored(rows[6][s < 0 ? 0 : 7] == 507 ? "port-tower" : "port-tower-low"),
		       s * 112);
}

// The speckled stone on the roofs of the Senate, free of rubble. It repeats every 16 by 18 texels.
std::function<UV(double, double)> Builder::senateRoof()
{
	const auto stone =
	    detail(48, 54, [&](int x, int y) { return sprite(757, 25 + x % 16, 16 + y % 18); });
	return [stone](double u, double v) { return stone(2 + 2 * u, 2 + 2 * v); };
}

void Builder::senate(Model &m)
{
	auto arcade = detail(8, 16, [&](int x, int y) { return sprite(780, 16 + x, 10 + y); });
	auto ribbon = detail(7, 14, [&](int x, int y) { return sprite(775, 34 + x, 18 + y); });
	auto glazing = detail(7, 10, [&](int x, int y) { return sprite(753, 38 + x, 21 + y); });
	auto picture = [](Sheet sheet)
	{ return [sheet](double u, double v) { return sheet(2 + 2 * u, 2 + 2 * v); }; };
	m = *authored("senate", {{"arcade", picture(arcade)},
	                         {"ribbon", picture(ribbon)},
	                         {"glazing", picture(glazing)},
	                         {"roof", senateRoof()}});
}

void Builder::architecture(Model &m, const Rows &rows, int t)
{
	if (t == 357)
		m = *authored("plain-block-357");
	else if (t == 484)
		m = *authored("port-wall-" + std::to_string(rows[0][0] == 496 ? 488 : rows[0][0]));
	else if (t == 478)
		m = *authored("port-fin");
	else if (t == 497 || t == 506)
		m = *authored("port-dish-" + std::to_string(t));
	else if (t == 498 || t == 509)
		m = *authored("port-wing-" + std::to_string(t));
	else if (t == 244)
		sunBeds(m, rows);
	else if (t == 232)
		m = *authored("concourse");
	else if (t == 401)
		works(m, 16 * (int(rows.size()) - 7));
	else if (t == 319)
		m = *authored("red-bays");
	else if (t == 719)
		m = *authored("terraces", {{"roof", senateRoof()}});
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
		m = *authored("arboretum", {{"view", composite(padded, 4)}});
	}
}

namespace
{
void podium(Model &m, const Rows &rows)
{
	m = *authored("podium");
	constexpr int wings[] = {14, 4, 1, 11}, corners[] = {15, 12, 0, 3};
	for (int k = 0; k < 4; k++)
	{
		if (rows[0][wings[k]])
			append(m, authored("podium-wing-" + std::to_string(k)));
		int corner = corners[k], rise = rows[2][corner] ? 42 : rows[1][corner] ? 30 : 0;
		if (rise)
			append(m, authored("podium-fin-" + std::to_string(k) + "-" + std::to_string(rise)));
	}
}

void furnaceBank(Model &m, const Rows &rows)
{
	int depth = int(rows[0].size()) / 3, end = 16 * depth;
	m = *authored("furnace-spine");
	for (auto &q : m.quads)
		for (auto &p : q.points)
			p.y *= (end - 12) / 52.;
	auto hall =
	    authored("furnace-hall", {{"tile", [](double u, double v) { return tileUV(672, u, v); }}});
	for (int j = 0; j < depth; j++)
	{
		int t = rows[2][3 * j + 1];
		if (t != 698 && t != 673)
			continue;
		Point offset{0, 16 + 32 * j - end, 0};
		append(m, hall, offset);
		append(m, authored(rows[3][3 * j + 1] == 675 ? "furnace-stack-70" : "furnace-stack-64"),
		       offset);
		if (j + 3 == depth)
			append(m, authored("furnace-entry"), offset);
		if (j + 3 < depth)
			append(m, authored("furnace-pipe"), offset);
	}
}

void terminalWing(Model &m, int half)
{
	append(m, authored("terminal-wall"), {0, 0, 0}, half / 96.);
	auto bay = authored("terminal-bay");
	for (int x = 96 - half; x < half - 32; x += 128)
		append(m, bay, {x, 0, 0});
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
	// Keep the foot and door sill fixed below the extensible drum.
	int extra = (int(rows.size()) - 6) * 16;
	auto lift = [extra](Model &part)
	{
		for (auto &q : part.quads)
			for (auto &p : q.points)
				if (p.z > 3)
					p.z += extra;
	};
	m = *authored("rotunda",
	              {{"dome", [slot](double u, double v) { return UV{slot + 102 + u, 1920 + v}; }}});
	lift(m);
	for (int z = 18; z <= 18 + extra; z += 16)
	{
		append(m, authored("rotunda-ceiling"), {0, 0, z});
		if (z < 18 + extra)
			append(m, authored("rotunda-belt"), {0, 0, z});
	}
	auto entry = authored("rotunda-entry");
	lift(*entry);
	append(m, entry);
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
			m = *authored("blue-vault-" + std::to_string(t));
			break;
		case 889:
		case 887:
		case 885:
			m = *authored("lantern-" + std::to_string(rows.size()) +
			              (rows.back()[0] == 884 ? "-tip" : ""));
			break;
		case 393:
		case 397:
			m = *authored("garden-" + std::to_string(t));
			break;
		case 688:
			furnaceBank(m, rows);
			break;
		case 552:
			terminalWing(m, 16 * rows[0].size());
			break;
		case 516:
			m = *authored("watchtower");
			break;
		case 354:
			m = *authored(rows.size() == 2 ? "approach-full" : "approach",
			              {{"left", [](double u, double v) { return tileUV(354, u, v); }},
			               {"right", [](double u, double v) { return tileUV(355, u, v); }}});
			break;
		case 400:
		case 409:
			m = *authored("cross-link-" + std::to_string(t));
			break;
		case 590:
		case 356:
		case 357:
		case 363:
			m = *authored("plinth-" + std::to_string(t == 590 ? 590 : rows.size()));
			break;
		default:
			m = *authored("landing-" + std::to_string(t));
	}
}
} // namespace OpenApoc::City3D
