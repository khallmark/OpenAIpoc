"""livetrial.py SRC: SCRATCH trial of step 8a and 8c on a copy of develop. Not repository code."""
import sys
root = sys.argv[1] + "/game/ui/tileview/"
def sub(f, *pairs):
    s = open(root + f).read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, a[:60], s.count(a)); s = s.replace(a, b)
    open(root + f, "w").write(s)
sub("battleplugin.cpp",
 ("		cloud.seed = std::fmod(d->position.x * .37f + d->position.y * .71f, 1.f);\n		clouds.push_back(cloud);\n		shine(d->position",
  '''		cloud.seed = std::fmod(d->position.x * .37f + d->position.y * .71f, 1.f);
		// Smoke and gas spread as doodads too, but they do not burn.
		const auto &id = d->type.id;
		if (id == "DOODAD_18_SMOKE" || id == "DOODAD_19_ALIEN_GAS" || id == "DOODAD_20_STUN_GAS")
		{
			cloud.kind = OA_SMOKE;
			cloud.radius = 15;
			put(cloud.color, color * light);
			cloud.alpha = 1 - cloud.age;
			clouds.push_back(cloud);
			continue;
		}
		clouds.push_back(cloud);
		shine(d->position'''),
 ("			if (sprite && !picture)\n				picture = sprite;\n",
  '''			if (sprite)
			{
				auto spread = [&](const sp<Image> &p)
				{ const auto c = hue(p, palette).color; return std::max({c.x, c.y, c.z}) - std::min({c.x, c.y, c.z}); };
				if (!picture || spread(sprite) > spread(picture))
					picture = sprite;
			}
'''))
sub("live3d/battle.cpp",
 ("r * (soot ? .3f : .6f) * part(n, 2)", "r * (soot ? .3f : .75f) * part(n, 2)"),
 ("sprite(at, up, r * .7f, color, .8f * c.alpha * (1 - k), Fire, c.seed * 90 + n);", "sprite(at, up, r * 1.15f, color, .5f * c.alpha * (1 - k), Fire, c.seed * 90 + n);"),
 ("sprite(at, 6 + n * 3.f, c.radius, c.color, c.alpha * .3f, Smoke", "sprite(at, 6 + n * 3.f, c.radius * 1.2f, c.color, c.alpha * .65f, Smoke"))
