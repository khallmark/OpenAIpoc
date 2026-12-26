"""Add the test-only `gs break X Y Z` command to a checkout. Never commit it. python3 add-break.py CHECKOUT"""
import sys
p = sys.argv[1] + '/game/state/gamestateintrospect.cpp'; t = open(p).read()
if 'q.substr(0, 6) == "break "' in t: raise SystemExit('already there')
i = t.index('if (q == "time")')
t = t[:i] + '''if (q.size() > 6 && q.substr(0, 6) == "break ")
	{
		int x = 0, y = 0, z = 0;
		std::sscanf(q.c_str() + 6, "%d %d %d", &x, &y, &z);
		std::vector<sp<Scenery>> hit;
		for (auto &sc : state.current_city->scenery)
			if (sc->initialPosition == Vec3<int>{x, y, z} && sc->isAlive() && sc->tileObject)
				hit.push_back(sc);
		for (auto &sc : hit)
			sc->die(state, false);
		return format("broken={0}", hit.size());
	}
	''' + t[i:]
j = t.index('#include'); open(p, 'w').write(t[:j] + '#include "game/state/city/scenery.h"\n#include <cstdio>\n' + t[j:])
