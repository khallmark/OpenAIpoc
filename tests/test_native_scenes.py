"""CPU regressions for Live 3D without an EGL context or a configured game build."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
VIEW = ROOT / "game/ui/tileview"
LIVE = VIEW / "live3d"
ART = ROOT / "tools/city-explorer/models"


def run_cpp(source):
    with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
        exe = Path(tmp) / "check"
        subprocess.run(["clang++", "-std=c++17", "-I", ROOT, "-I", ROOT / "dependencies/glm",
                        "-I", ROOT / "dependencies/fmt/include", "-x", "c++", "-", "-o", exe],
                       input=source, text=True, check=True)
        return subprocess.check_output([exe], text=True).splitlines()


class NativeScenes(unittest.TestCase):
    def test_motion(self):
        # Exercise the real CPU selector, pose sampler and appearance lookup with no GL context.
        source = (LIVE / "people.cpp").read_text()
        header = (LIVE / "people.h").read_text().replace("#pragma once", "")
        header = header.replace("#include <GLES3/gl3.h>", "using GLuint=unsigned; using GLint=int;")
        header = header.replace("private:", "public:")
        code = header + r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstring>
#include <iostream>
#include <glm/gtc/type_ptr.hpp>
namespace OpenApoc {
constexpr float RISE = 1.633f, DEEP = .2f;
People::People(const std::string &) {}
'''
        for start, end in [("glm::mat4 matrix(", "// How much a state"),
                           ("glm::quat swing(", "} // namespace"),
                           ("People::Model *People::find", "static bool validIndices"),
                           ("People::Pose People::pose", "People::Outfit People::outfit")]:
            code += source[source.index(start):source.index(end, source.index(start))]
        code += '''
}
using namespace OpenApoc;
using Model = People::Model;
int main()
{
	People people("");
	people.names = {"sac_3", "tube_1", "hips"};
	auto add = [&](Model &model, const char *name, const char *bone, glm::vec4 q,
	               std::initializer_list<float> values)
	{
		int id = std::string(bone) == "hips" ? 2 : 1;
		if (model.nodes.empty())
		{
			model.nodes.push_back({0, -1, {}, glm::vec3(1), glm::quat(1, 0, 0, 0)});
			model.nodes.push_back({id, 0, {}, glm::vec3(1), glm::quat(q.w, q.x, q.y, q.z)});
		}
		int n = people.floats.size();
		people.floats.insert(people.floats.end(), {0, 1});
		people.floats.insert(people.floats.end(), values);
		model.clips[name] = {1, {{id, 1, 2, n, n + 2, false}}};
	};
'''
        for name, var in [("brainsucker", "b"), ("hyperworm", "h"), ("multiworm", "m"),
                          ("multiworm-egg", "e"), ("multiworm-egg-turned", "t"),
                          ("queenspawn", "queen")]:
            data = (ART / "glb" / (name + ".glb")).read_bytes()
            size = struct.unpack_from("<I", data, 12)[0]
            doc = json.loads(data[20:20 + size])
            info = doc["scenes"][0]["extras"]["openapoc"]
            code += f'Model {var}; {var}.art = "{info.get("art", "")}";\n'
            for anim in doc["animations"]:
                code += f'{var}.clips["{anim["name"]}"];\n'
                if anim["name"] not in ("swing_0", "swing_2", "fire", "down"):
                    continue
                bone = "hips" if var == "b" else "tube_1"
                for ch in anim["channels"]:
                    target = ch["target"]
                    node = doc["nodes"][target["node"]]
                    if node["name"] != bone or target["path"] != "rotation":
                        continue
                    sampler = anim["samplers"][ch["sampler"]]
                    accessor = doc["accessors"][sampler["output"]]
                    view = doc["bufferViews"][accessor["bufferView"]]
                    offset = 28 + size + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
                    # Two samples suffice to detect looping and loss of the firing rotation.
                    count = accessor["count"]
                    values = [v for i in (0, count // 2 if anim["name"] == "fire" else count - 1)
                              for v in struct.unpack_from("<4f", data, offset + 16 * i)]
                    code += f'add({var}, "{anim["name"]}", "{bone}", '
                    bind = node.get("rotation", [0., 0., 0., 1.])
                    code += "{" + ", ".join(str(v) + "f" for v in bind) + "}, "
                    code += "{" + ", ".join(str(v) + "f" for v in values) + "});\n"
        result = run_cpp(code + r'''

	people.covers["egg"] = {&t, &e};
	assert(people.find("egg", "mwegga mweggb mwegg1") == &e);
	assert(people.find("egg", "mwegga mweggb mwegg2") == &t);
	for (auto egg : {&e, &t})
	{
		OABattleUnit unit{};
		unit.nextHand = unit.hand = OA_FIRING;
		unit.handDone = .5f;
		auto world = [&](float angle)
		{
			unit.facing = angle;
			auto pose = people.pose(*egg, people.steps(unit, *egg, 0, 0), 0, nullptr);
			for (auto &bone : pose)
				bone = stand(unit.position, egg->yaw(angle)) * bone;
			return pose;
		};
		auto north = world(0), east = world(float(M_PI_2));
		assert(north[0] == east[0]);
		for (int i = 0; i < 3; ++i)
		{
			assert(std::abs(north[1][i].x - east[1][i].y) < .001);
			assert(std::abs(north[1][i].y + east[1][i].x) < .001);
		}
	}
	// The five facings of extractAnimationPackQ() and the pose of the same sprites in the GLB.
	const std::pair<int, const char *> facings[] = {
	    {2, "swing_7"}, {3, "swing_0"}, {4, "swing_1"}, {5, "swing_2"}, {6, "swing_3"}};
	for (int hand : {OA_AT_EASE, OA_FIRING})
		for (auto [eighth, name] : facings)
		{
			OABattleUnit unit{};
			unit.facing = float(eighth * M_PI / 4);
			unit.hand = unit.nextHand = hand;
			auto steps = people.steps(unit, queen, 0, .1);
			if (steps.size() != 1 || steps[0].clip != name || steps[0].share)
				std::cout << "queenspawn facing " << eighth << " got " << steps[0].clip << '\n';
			// Her body never turns.
			assert(queen.yaw(unit.facing) == queen.yaw(0));
		}
	add(queen, "swing_7", "hips", {0, 0, 0, 1}, {0, 0, 0, 1, 0, 0, 0, 1});
	add(queen, "swing_3", "hips", {0, 0, 0, 1}, {0, 1, 0, 0, 0, 1, 0, 0});
	auto turned = [&](int eighth)
	{
		OABattleUnit unit{};
		unit.facing = float(eighth * M_PI / 4);
		return people.pose(queen, people.steps(unit, queen, 0, .1), 0, nullptr);
	};
	assert(turned(2) != turned(6));
	OABattleUnit u{};
	u.handDone = u.bodyDone = .5f;
	auto check = [&](const Model &model, int body, int next, const char *name, float time = -1)
	{
		u.body = body;
		u.nextBody = next;
		auto steps = people.steps(u, model, 0, .1);
		auto s = steps.front();
		if (s.clip != name || (time >= 0 && (!s.share || time != s.time)))
			std::cout << name << " got " << s.clip << " at " << s.time << '\n';
		if (model.clips.count("swing_0") &&
		    (steps.size() != 2 || steps.back().clip != (u.facing == 0 ? "swing_0" : "swing_2")))
			std::cout << "missing tube pose\n";
	};
	u.gait = OA_BRAINSUCK;
	check(b, OA_JUMPING, OA_JUMPING, "suck");
	u.gait = OA_WALK;
	check(b, OA_JUMPING, OA_JUMPING, "jump");
	u.gait = OA_STILL;
	check(b, OA_DOWNED, OA_DOWNED, "down", 1);
	auto down = [&](double time)
	{ return people.pose(b, people.steps(u, b, 0, time), 0, nullptr); };
	assert(down(.1).size() == 2 && down(.1) == down(.8));
	auto &track = b.clips.at("down").tracks.at(0);
	auto q = people.floats.data() + track.values + 4;
	auto end = glm::mat4_cast(glm::normalize(glm::quat(q[3], q[0], q[1], q[2])));
	assert(glm::length(down(.1)[1][1] - end[1]) < .0001f);
	Model breathing;
	breathing.clips["downed"] = breathing.clips["down"] = {};
	check(breathing, OA_DOWNED, OA_DOWNED, "downed");
	check(b, OA_THROWING, OA_THROWING, "hatch", 0);
	check(b, OA_THROWING, OA_STANDING, "hatch", .5);
	check(m, OA_KNEELING, OA_PRONE, "stretch", .5);
	check(m, OA_PRONE, OA_KNEELING, "gather", .5);
	check(e, OA_STANDING, OA_STANDING, "idle");
	u.hand = u.nextHand = OA_FIRING;
	u.facing = float(M_PI_2);
	check(t, OA_STANDING, OA_STANDING, "fire", .5);
	check(h, OA_STANDING, OA_STANDING, "bite", .5);
	check(m, OA_PRONE, OA_PRONE, "spit", .5);
}
''')
        self.assertEqual(result, [])

    def test_egg_bindings(self):
        source = (ROOT / "tools/bake_battle_models.py").read_text()
        rows = json.loads((ART / "checklist.json").read_text())
        scope = {"rows": [row for row in rows if row.get("model")]}
        exec(source[source.index("same = {"):source.index("    pack, models =")], scope)
        self.assertNotIn(("AGENTTYPE_MULTIWORM_EGG", "multiworm-egg"), scope["same"])
        self.assertTrue("animation_packs" in (VIEW / "battleplugin.cpp").read_text())

    def test_scene_recovery(self):
        run_cpp(r'''
#include "game/ui/tileview/live3d/retry.h"
#include <cassert>
int main()
{
	OpenApoc::SceneRetry retry;
	assert(retry.again());
	retry.success();
	assert(retry.again());
	assert(retry.again());
	assert(!retry.again());
}
''')

    def test_tileset(self):
        source = (LIVE / "battle.cpp").read_text()
        check = source[source.index("int tilesetNumber"):]
        run_cpp(r'''
#include <cassert>
#include <cctype>
#include <string>
#include <algorithm>
''' + check[:check.index("\n}") + 2] + r'''
int main()
{
	assert(tilesetNumber("06OFFICE", "06office") == 6);
	assert(tilesetNumber("08PORT", "06office") == -1);
	assert(tilesetNumber("06other", "06office") == -1);
	assert(tilesetNumber("-1", "-1") == -1);
	assert(tilesetNumber("1x", "1x") == -1);
	assert(tilesetNumber("", "") == -1);
}
''')

    def test_city(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            exe = Path(tmp) / "city"
            subprocess.run(["clang++", "-std=c++17", "-I.", "-Idependencies/glm",
                            "-Idependencies/fmt/include", "-ffunction-sections",
                            "-Wl,-dead_strip" if sys.platform == "darwin" else "-Wl,--gc-sections",
                            "tests/test_native_city.cpp", VIEW / "citymesh.cpp",
                            VIEW / "cityfade.cpp", VIEW / "citylight.cpp", "-o", exe],
                           cwd=ROOT, check=True)
            subprocess.run([exe], check=True)


if __name__ == "__main__":
    unittest.main()
