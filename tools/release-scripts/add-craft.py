"""Add the test-only `gs craft_rows` city command to a checkout: ten craft types near the base in four rows,
whole, at 40% health, stunned and crashed. Never commit it. python3 add-craft.py CHECKOUT"""
import sys
p = sys.argv[1] + '/game/state/gamestateintrospect.cpp'; t = open(p).read()
if '"craft_rows"' in t: raise SystemExit('already there')
i = t.index('if (q == "time")')
t = t[:i] + '''if (q == "craft_rows")
	{
		const auto b = state.current_base->building->bounds;
		const Vec3<float> middle{(b.p0.x + b.p1.x) / 2.f, (b.p0.y + b.p1.y) / 2.f, 12.f};
		const char *types[] = {"AIRTAXI", "AUTOTAXI", "AIRTRANS", "CONSTRUCTION_VEHICLE", "CIVILIAN_CAR",
		                       "PHOENIX_HOVERCAR", "VALKYRIE_INTERCEPTOR", "ALIEN_PROBE", "ALIEN_ESCORT",
		                       "ALIEN_FAST_ATTACK_SHIP"};
		int made = 0;
		for (int row = 0; row < 4; row++)
			for (int col = 0; col < 10; col++)
			{
				const float a = (col - 4.5f) * 1.3f, r = (row - 2.f) * 1.6f;
				auto v = state.current_city->placeVehicle(
				    state, {&state, UString("VEHICLETYPE_") + types[col]},
				    col < 7 ? state.getPlayer() : state.getAliens(),
				    middle + Vec3<float>{a + r, r - a, 0.f});
				if (row == 1)
					v->health = v->getMaxHealth() * 2 / 5;
				if (row == 2)
					v->stunTicksRemaining = 1000000;
				if (row == 3)
					v->crashed = true;
				made++;
			}
		return format("made={0} at={1},{2},{3}", made, middle.x, middle.y, middle.z);
	}
	''' + t[i:]
j = t.index('#include'); open(p, 'w').write(t[:j] + '#include "game/state/city/base.h"\n#include "game/state/city/building.h"\n#include "game/state/city/vehicle.h"\n#include "game/state/rules/city/vehicletype.h"\n' + t[j:])
