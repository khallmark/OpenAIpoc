"""Add test-only battle commands to a checkout: `gs reveal`, `gs blast X Y Z POWER`, `gs clusters`. Never commit them. python3 add-blast.py CHECKOUT"""
import sys
p = sys.argv[1] + '/game/state/gamestateintrospect.cpp'; t = open(p).read()
if '"reveal"' in t: raise SystemExit('already there')
i = t.index('if (q == "time")')
t = t[:i] + '''if (state.current_battle && q == "reveal")
	{
		for (auto &o : state.current_battle->visibleTiles)
			std::fill(o.second.begin(), o.second.end(), true);
		for (auto &o : state.current_battle->visibleBlocks)
			std::fill(o.second.begin(), o.second.end(), true);
		return "revealed=1";
	}
	if (state.current_battle && q.size() > 6 && q.substr(0, 6) == "blast ")
	{
		int x = 0, y = 0, z = 0, power = 0;
		std::sscanf(q.c_str() + 6, "%d %d %d %d", &x, &y, &z, &power);
		state.current_battle->addExplosion(state, {x, y, z}, nullptr,
		                                   {&state, "DAMAGETYPE_EXPLOSIVE"}, power, 10, state.getPlayer(),
		                                   nullptr);
		return "blast=1";
	}
	if (state.current_battle && q == "clusters")
	{
		std::map<std::tuple<int, int, int>, int> count;
		int alive = 0, gone = 0;
		for (auto &mp : state.current_battle->map_parts)
		{
			if (mp->type->type != BattleMapPartType::Type::Feature)
				continue;
			if (!mp->isAlive())
			{
				gone++;
				continue;
			}
			if (!mp->type->damaged_map_part || mp->type->constitution > 60)
				continue;
			alive++;
			const auto at = Vec3<int>(mp->position);
			for (int dx = -2; dx < 3; dx++)
				for (int dy = -2; dy < 3; dy++)
					count[{at.x + dx, at.y + dy, at.z}]++;
		}
		std::vector<std::pair<int, std::tuple<int, int, int>>> best;
		for (auto &c : count)
			best.push_back({c.second, c.first});
		std::sort(best.rbegin(), best.rend());
		UString text = format("alive={0} gone={1}", alive, gone);
		std::vector<Vec3<int>> taken;
		for (auto &b : best)
		{
			const auto [x, y, z] = b.second;
			bool near = false;
			for (auto &o : taken)
				near = near || (std::abs(o.x - x) < 14 && std::abs(o.y - y) < 14);
			if (near)
				continue;
			taken.push_back({x, y, z});
			text += format(" at={0},{1},{2},{3}", x, y, z, b.first);
			if (taken.size() == 4)
				break;
		}
		return text;
	}
	''' + t[i:]
j = t.index('#include'); open(p, 'w').write(t[:j] + '#include "game/state/battle/battle.h"\n#include "game/state/battle/battleexplosion.h"\n#include "game/state/battle/battlemappart.h"\n#include "game/state/rules/battle/battlemapparttype.h"\n#include <algorithm>\n#include <map>\n#include <tuple>\n' + t[j:])
