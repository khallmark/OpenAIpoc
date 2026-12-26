#include "game/ui/tileview/citymesh.h"
#include <algorithm>

namespace OpenApoc::City3D
{
void Builder::buildings()
{
	// Identify complete assemblies by tile runs. Leave damaged or partial modules as voxels.
	std::map<Rows, sp<Model>> patterns;
	bool districtPass = false;
	auto rebuild = [&](int type, int p, int n, int m, int h, int low = 0, int high = 0) -> bool
	{
		if (p < 10000 || p % 100 + n > 100 || p / 100 % 100 + m > 100 || p / 10000 + h > 10)
			return false;
		Rows rows(h);
		std::vector<int> cells;
		auto include = [&](int v, int z)
		{
			bool debris = v >= 356 && v <= 369, part = v >= low && v <= high;
			switch (type)
			{
				case 232:
				case 350:
				case 478:
				case 484:
				case 639:
				case 824:
				case 466:
				case 552:
				case 354:
					return part;
				case 516:
					return part && v != 509;
				case 393:
				case 397:
					return v == 356 || v == 357 || part;
				case 244:
					return !z || v != 0;
				case 401:
					return part || (v >= 468 && v <= 473);
				case 504:
					return debris || (part && v != 506);
				case 319:
					return v == 363 || (part && mesh.tiles[v].general);
				case 781:
					return (part && v != 776) || (!z && debris);
				default:
					return debris || part;
			}
		};
		for (int z = 0; z < h; z++)
			for (int y = 0; y < m; y++)
				for (int x = 0; x < n; x++)
				{
					int q = p + x + 100 * y + 10000 * z, v = tile(q);
					if (low && !include(v, z))
					{
						rows[z].push_back(0);
						continue;
					}
					if (!v || scene.parts[q] != Part::Original)
						return false;
					cells.push_back(q);
					rows[z].push_back(v);
				}
		if (cells.empty())
			return false;
		auto &model = patterns[rows];
		if (!model)
		{
			model = mksp<Model>();
			// A node named tile-951 stands wherever part 951 does, without an entry in any list.
			const auto own = "tile-" + std::to_string(type);
			// Route only after matching. District landings 142 and 159 share the office range.
			if (cells.size() == 1 && hasAuthored(own))
				*model = *authored(
				    own, {{"tile", [type](double u, double v) { return tileUV(type, u, v); }}});
			else if (type >= 195 && type <= 208)
				slum(*model, type);
			else if ((type >= 134 && type <= 168 && type != 142 && type != 159) ||
			         (type >= 890 && type <= 932))
				office(*model, type);
			else if (districtPass)
				district(*model, rows, type);
			else
				landmark(*model, rows, type);
			// The parts of the Space Port's lot are smooth, not masonry.
			clad(*model,
			     !districtPass && (type == 478 || type == 484 || type == 497 || type == 506));
		}
		auto &item = place(model, p, 0, 0, 16 * std::hypot(n, m) + 2, Part::Rebuilt);
		item.center += Point{16 * (n - 1), 16 * (m - 1), 0};
		for (int q : cells)
			scene.parts[q] = Part::Rebuilt;
		return true;
	};
	for (int p = 10000; p < 100000; p++)
	{
		int t = tile(p);
		if (!t || scene.parts[p] != Part::Original)
			continue;
		auto at = [&](int d) { return tile(p + d); };
		if (hasAuthored("tile-" + std::to_string(t)))
		{
			rebuild(t, p, 1, 1, 1);
			continue;
		}
		if (t == 140 || t == 141 || (t >= 143 && t <= 145) || (t >= 148 && t <= 151) || t == 153 ||
		    t == 154 || t == 155 || t == 158 || (t >= 160 && t <= 168) || (t >= 197 && t <= 208) ||
		    (t >= 890 && t <= 932))
			rebuild(t, p, 1, 1, 1);
		if (t == 889 && at(10000) == 888 && at(20000) == 887 && at(30000) == 886 &&
		    at(40000) == 885 && at(50000) == 884)
			rebuild(t, p, 1, 1, 6);
		if (t == 257 && at(1) == 258)
		{
			int q = p + 100;
			while (tile(q) == 255 && tile(q + 1) == 256)
				q += 100;
			if (tile(q) == 253 && tile(q + 1) == 254)
				rebuild(t, p - 20000, 2, 1 + (q - p) / 100, 3);
		}
		if (t == 234 && at(1) == 235 && at(100) == 233 && at(101) == 236)
			rebuild(t, p - 10000, 2, 2, 2);
		if (t == 417 && at(1) == 416 && at(100) == 415 && at(101) == 414 && at(-70000) == 441)
			rebuild(t, p - 70000, 2, 2, 8);
		if (t == 364 && at(2) == 313 && at(20001) == 301 && at(20201) == 299)
			rebuild(301, p, 3, 3, 3, 299, 313);
		if (t == 365 && at(3) == 823 && at(30000) == 782 && at(40203) == 793)
			rebuild(782, p, 4, 4, 5, 782, 823);
		if (t == 359 && at(2) == 287 && at(10101) == 281)
			rebuild(281, p, 3, 2, 2, 280, 287);
		if (t == 340 && at(3) == 343 && at(-19997) == 353)
			// Two halls can stand one behind the other. The apron of the rear one ends at the
			// front one.
			rebuild(350, p - 20000, 4, at(200) == 340 ? 2 : 3, 3, 340, 357);
		if (t == 612 && at(-10000) == 614)
		{
			int rear = at(-10100) == 615;
			rebuild(t, p - 80000 - 100 * rear, 2, 2 + rear, 9, 612, 631);
		}
		if (t == 706 && at(100) == 705 && at(60000) == 716)
			rebuild(t, p, 1, 2, 7);
		if (t == 694 && at(201) == 686 && at(301) == 684)
		{
			int n = 4;
			while (at(100 * n + 1) == 684)
				n++;
			if (at(100 * n + 1) == 673 && at(100 * n + 20001) == 676)
				rebuild(t, p - 20000, 3, n + 3, 5, 657, 702);
		}
		if (t == 655 && at(1) == 654)
			rebuild(t, p, 1, 1, 1);
		if (t == 654 && at(1) == 635 && at(10000) == 640 && at(10001) == 637)
			rebuild(t, p, 2, 1, 2);
		if (t == 634 && !at(10000) && at(10001) == 638 && at(10002) == 636)
			rebuild(639, p, 3, 1, 2, 632, 638);
		if (t == 639 && at(1) == 638 && at(2) == 636)
		{
			if (at(-10000) == 634)
				rebuild(t, p - 10000, 3, 1, 2);
			else if (!at(-10000) && at(-9999) == 633 && at(-9998) == 632 && rebuild(t, p, 3, 1, 1))
			{
				scene.instances.back().center.z -= 16;
				scene.parts[p - 9999] = scene.parts[p - 9998] = Part::Rebuilt;
			}
		}
		if (t == 656 && at(1) == 641)
			for (int h : {5, 7})
				if (at(10000 * (h - 1)) == 652 && at(10000 * (h - 1) + 1) == 653)
					rebuild(t, p, 2, 1, h);
	}
	// Trace the copper edge first: adjacent beds may touch on any side.
	auto bed = [&](int p)
	{
		int x = p % 100, y = p / 100 % 100, n = 2;
		while (x + n <= 100 && tile(p + n - 1) == 247)
			n++;
		if (x + n > 100 || tile(p + n - 1) != 248)
			return;
		auto row = [&](int q, int left, int mid, int right)
		{
			if (tile(q) != left || tile(q + n - 1) != right)
				return false;
			for (int i = 1; i < n - 1; i++)
				if (tile(q + i) != mid)
					return false;
			return true;
		};
		if (!row(p + 10000, 0, 0, 0))
			return;
		int m = 1;
		while (m <= y && tile(p - 100 * m) == 249)
		{
			int q = p - 100 * m;
			if (!row(q, 249, 250, 251) || !row(q + 10000, 243, 242, 240))
				return;
			m++;
		}
		if (m == 1)
			return;
		int back = p - 100 * m;
		if (m <= y && row(back, 364, 363, 252) && row(back + 10000, 244, 245, 241))
			m++;
		else if (m <= y && (!row(back, 0, 0, 0) || !row(back + 10000, 0, 0, 0)))
			return;
		rebuild(244, p - 100 * (m - 1), n, m, 2, 240, 252);
	};
	// The large assemblies follow the smaller panels in the shared texture atlas.
	for (int p = 10000; p < 100000; p++)
	{
		int t = tile(p);
		if (!t || scene.parts[p] != Part::Original)
			continue;
		auto at = [&](int d) { return tile(p + d); };
		if ((t >= 134 && t <= 139) || t == 497 || t == 506 || t == 498 || t == 509)
			rebuild(t, p, 1, 1, 1);
		if (t == 357 && at(10000) == 356 && at(1) == 139 && at(10001) == 135)
			rebuild(t, p, 1, 1, 2);
		if ((t == 484 || t == 486 || t == 487 || t == 488 || t == 492 || t == 494 || t == 495 ||
		     t == 496) &&
		    at(10000) >= 481 && at(10000) <= 493)
			rebuild(484, p, t == 484 ? 2 : 1, 1, 2, 481, 496);
		if (t == 478 && at(100) == 477 && at(20000) == 474)
		{
			rebuild(t, p, 1, 2, 3, 474, 478);
			if (footprints[p % 10000])
				aprons.insert(apron(p - 10000));
		}
		if (t == 504 && at(7) == 516 && at(60002) == 518 && at(60105) == 527)
			rebuild(t, p, 8, 2, 7, 498, 564);
		if (t == 246)
			bed(p);
		if (t == 365 && at(2) == 278)
		{
			int q = p + 10000;
			while (tile(q) == 270 && tile(q + 102) == 273)
				q += 10000;
			if (tile(q + 1) == 268 && tile(q + 101) == 267)
				rebuild(268, p, 3, 2, 1 + (q - p) / 10000, 267, 278);
		}
		if (t == 232 && at(2) == 231 && at(10001) == 227)
			rebuild(t, p, 3, 1, 2, 227, 232);
		if (t == 401 && at(1) == 402 && at(10001) == 399 && at(-50000) == 470)
		{
			int h = 7;
			while (at(10000 * (h - 5)) == 398)
				h++;
			rebuild(t, p - 50000, 3, 1, h, 398, 412);
		}
		if (t == 336 && at(10001) == 331 && at(20301) == 320)
			rebuild(319, p - 1, 3, 4, 3, 314, 339);
		if (t == 781 && at(497) == 770 && at(40299) == 751)
			rebuild(t, p - 4, 5, 7, 5, 751, 781);
		if (t == 719 && at(2) == 721 && at(-49898) == 749)
			rebuild(t, p - 50100, 3, 3, 6, 719, 750);
		if (t == 362 && at(302) == 394 && at(30201) == 370)
			rebuild(t, p, 3, 4, 4, 370, 397);
	}
	districtPass = true;
	for (int p = 10000; p < 100000; p++)
	{
		int t = tile(p);
		if (t == 824 && tile(p - 202) == 832)
		{
			int h = 1;
			while (tile(p + 10000 * h) == 835)
				h++;
			if (tile(p + 10000 * (h + 3)) == 868 && domeCount < atlasWidth / 256)
				rebuild(t, p - 302, 4, 4, h + 4, 824, 874);
		}
		if (t == 466 && tile(p + 10000) == 441)
			rebuild(t, p - 101, 4, 4, 3, 442, 466);
	}
	for (int p = 10000; p < 100000; p++)
	{
		int t = tile(p);
		if (!t || scene.parts[p] != Part::Original)
			continue;
		if (t == 889 || t == 887 || t == 885)
		{
			int q = p + 10000;
			while (tile(q) >= 884 && tile(q) <= 889)
				q += 10000;
			if (tile(q - 10000) == 884 || tile(q - 10000) == 885)
				rebuild(t, p, 1, 1, (q - p) / 10000);
		}
		if ((t == 393 && tile(p + 300) == 392) || (t == 397 && tile(p + 300) == 394))
			rebuild(t, p, 1, 4, 4, 370, 397);
		if (t == 688 && tile(p + 20000) == 694)
		{
			int q = p + 301;
			while (tile(q) == 678)
				q += 300;
			if (tile(q) == 659)
				rebuild(t, p, 3, 1 + (q - p - 1) / 100, tile(q + 39800) == 676 ? 5 : 4, 657, 702);
		}
		if (t == 516 && tile(p + 60000) == 507)
			rebuild(t, p, 1, 2, 7, 507, 516);
		if (t == 552 && tile(p + 1) == 559)
		{
			int q = p + 1;
			while (tile(q) == 559 && tile(q + 3) == 562)
				q += 4;
			if (tile(q) == 563)
				rebuild(t, p, q - p + 1, 1, 7, 517, 563);
		}
		if (t == 354 && tile(p + 1) == 355)
		{
			if (tile(p - 100) == 351 && scene.parts[p - 100] == Part::Original)
				rebuild(t, p - 100, 2, 2, 2, 344, 355);
			else
				rebuild(t, p, 2, 1, 1);
		}
		if (t == 590 && tile(p + 10000) == 585)
			rebuild(t, p, 1, 1, 2);
	}
	// Single-tile details must not claim cells needed by the assemblies above.
	for (int p = 10000; p < 100000; p++)
	{
		int t = tile(p);
		if (t <= 133 || scene.parts[p] != Part::Original || !mesh.tiles[t].building)
			continue;
		constexpr int cells[] = {195, 196, 146, 147, 156, 157, 481, 483, 489, 491, 400,
		                         409, 142, 159, 226, 413, 469, 607, 717, 718, 751};
		if (std::find(std::begin(cells), std::end(cells), t) != std::end(cells))
			rebuild(t, p, 1, 1, 1);
		auto plinth = [](int v) { return v == 356 || v == 357 || v == 363; };
		if (plinth(t))
		{
			int q = p + 10000;
			while (plinth(tile(q)) && scene.parts[q] == Part::Original)
				q += 10000;
			rebuild(t, p, 1, 1, (q - p) / 10000);
		}
	}
}
} // namespace OpenApoc::City3D
