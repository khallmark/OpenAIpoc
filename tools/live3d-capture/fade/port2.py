import pathlib,subprocess
exec(open('.amp/in/orb-backup/port.py').read().split("T='game")[0]); T='game/ui/tileview/'
old=subprocess.check_output(['git','show','3974a4f03:'+T+'tileview.cpp'],text=True)
a=old.index('std::pair<float, float> TileView::solid('); b=old.index('std::pair<Vec3<float>, Vec3<float>> TileView::clickRay')
edit(T+'tileview.cpp',('std::pair<Vec3<float>, Vec3<float>> TileView::clickRay',old[a:b]+'std::pair<Vec3<float>, Vec3<float>> TileView::clickRay'),
('''			bottom = top + way * to;
			top += way * from;
''','''			const auto start = top, first = top + way * from, last = top + way * to;
			for (float at = from; at < to;)
			{
				const auto [begin, end] = solid(start, way, at, to);
				top = start + way * begin;
				if (end >= to || map.findCollision(top, start + way * end,
				                                   {Type::Scenery, Type::Vehicle}, nullptr, true))
					break;
				at = end;
			}
			bottom = last;
			// Vehicles never fade.
			if (top != first)
				if (auto hit = map.findCollision(first, top, {Type::Vehicle}, nullptr, true))
					return {hit.position, bottom};
'''),
('''				const auto hit =
				    map.findCollision(top - lower, bottom - lower, {Type::Vehicle}, nullptr, true);
''','''				const auto hit = map.findCollision(first - lower, bottom - lower, {Type::Vehicle},
				                                   nullptr, true);
'''))
edit(T+'tileview.cpp',('		const bool open = tilePlugin->open(','		const bool open = tilePlugin && tilePlugin->open('))
edit(T+'tileview.h',('solid(Vec3<float> start, Vec3<float> way, float from, float to) const;','solid(Vec3<double> start, Vec3<double> way, double from,\n	                              double to) const;'))
