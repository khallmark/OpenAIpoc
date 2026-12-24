def sub(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert a in s,(p,a[:80]); s=s.replace(a,b,1)
    open(p,'w').write(s)
sub('tools/bake_live3d.py',[
('''  part LEVEL ERROR FIRST COUNT TEXTURED R G B METAL ROUGH GLOW_R GLOW_G GLOW_B
''','''  part LEVEL ERROR FIRST COUNT TEXTURED R G B METAL ROUGH GLOW_R GLOW_G GLOW_B MOVE
  move fan|flame ROOT and a column-major 4x4 matrix
'''),
('''A vertex is eight floats''','''MOVE is 0, or the number of the model's `move` line that places the part: a fan
turns about its Z axis and a flame grows from ROOT on it. A model of a damaged
craft has `:damaged` after its key.

A vertex is eight floats'''),
('''    vertices, base, records = [], 0, []
''','''    vertices, base, records, moves = [], 0, [], 0
'''),
('''        # A flame burns only under thrust. The first version draws none.
        if "mesh" not in node or name.startswith("flame"):
            continue
''','''        if "mesh" not in node:
            continue
        move, kind = 0, next((k for k in ("fan", "flame") if name.startswith(k)), None)
        if kind:
            moves += 1
            move = moves
            top = max(glb.array(p["attributes"]["POSITION"])[:, 2].max()
                      for p in glb.json["meshes"][node["mesh"]]["primitives"])
            values = " ".join(f"{v:.6g}" for v in world.T.reshape(-1))
            records.append(f"move {kind} {top:.6g} {values}")
            world = np.eye(4)
'''),
('groups.setdefault(material(glb, p["material"]), [])','groups.setdefault((*material(glb, p["material"]), move), [])'),
('header, blobs, offset, count = ["OAL1"]','header, blobs, offset, count = ["OAL2"]'),
('''        # Battle models have other units; a damaged variant covers the same type.
        if glb.info["kind"] not in ("craft", "ufo", "pod") or path.stem.endswith(".damaged"):
            continue
''','''        # Battle models have other units.
        if glb.info["kind"] not in ("craft", "ufo", "pod"):
            continue
        keys = glb.info.get("covers", [])
        if base := glb.info.get("variantOf"):
            keys = [f"{k}:damaged" for k in Glb(args.library / f"{base}.glb").info["covers"]]
'''),
('for key in glb.info["covers"]:','for key in keys:'),
])
T='game/ui/tileview/'
sub(T+'tilerenderer.h',[
('''		float shadow;      // height''','''		float thrust;      // 0 to 1, for engines
		float health;      // 0 to 1
		float shadow;      // height'''),
('''		int32_t lightCount;
''','''		int32_t lightCount;
		double seconds; // of the game's clock, for what turns and flickers
''')])
sub(T+'tileplugin.cpp',[
('''		object->road = v->type->isGround();
''','''		object->road = v->type->isGround();
		const float speed = glm::length(v->velocity), top = std::max(1, v->getSpeed());
		object->thrust = speed > 0 ? .3f + .6f * std::min(1.f, speed / top) : 0;
		object->health = float(v->getHealth()) / std::max(1, v->getMaxHealth());
'''),
('''	                   int(lights.size())};
''','''	                   int(lights.size()),
	                   (state.gameTime.getTicks() + state.current_city->map->stepFraction) /
	                       double(TICKS_PER_SECOND)};
''')])
L=T+'live3d/'
sub(L+'fleet.h',[
('''		float color[3], metalRough[2], glow[3];
	};
''','''		float color[3], metalRough[2], glow[3];
		int move; // one past its index, or zero
	};
	// A fan turns about its Z axis. A flame grows from its root on it.
	struct Move
	{
		bool flame;
		float root;
		glm::mat4 place;
	};
'''),
('''		std::map<int, Slot> slots;
''','''		std::map<int, Slot> slots;
		std::vector<Move> moves;
'''),
('''		glm::mat4 place;
		int level;
	};
''','''		glm::mat4 place;
		int level;
		float thrust;
	};
'''),
('''	int frames = 0;
''','''	int frames = 0;
	double seconds = 0;
'''),
('Model *find(const char *type);','Model *find(const std::string &type);\n	// Where a part is now, or nothing if it does not show.\n	std::optional<glm::mat4> placed(const Piece &piece, const Part &part) const;'),
])
sub(L+'fleet.cpp',[
('line != "OAL1"','line != "OAL2"'),
('''			    p.glow[1] >> p.glow[2];
			good =''','''			    p.glow[1] >> p.glow[2] >> p.move;
			good = p.move >= 0 && p.move <= int(model->moves.size()) &&'''),
('''		else
			good = false;
		good = good && bool(row);''','''		else if (kind == "move" && model)
		{
			std::string what;
			Move move;
			row >> what >> move.root;
			for (int i = 0; i < 16; i++)
				row >> glm::value_ptr(move.place)[i];
			move.flame = what == "flame";
			model->moves.push_back(move);
		}
		else
			good = false;
		good = good && bool(row);'''),
('Fleet::Model *Fleet::find(const char *type)','Fleet::Model *Fleet::find(const std::string &type)'),
('''	auto hull = object.type ? find(object.type) : nullptr;
''','''	auto hull = object.type ? find(object.type) : nullptr;
	if (hull && object.health < .5f)
		if (auto damaged = find(object.type + std::string(":damaged")))
			hull = damaged;
'''),
('pieces.push_back({hull, place, level(*hull)});','pieces.push_back({hull, place, level(*hull), object.thrust});'),
('pieces.push_back({item, place * slot->second.place, level(*item)});','pieces.push_back({item, place * slot->second.place, level(*item), object.thrust});'),
('''void Fleet::drawModel(''','''// See pose() in models/effects.js.
std::optional<glm::mat4> Fleet::placed(const Piece &piece, const Part &part) const
{
	if (!part.move)
		return piece.place;
	const auto &move = piece.model->moves[part.move - 1];
	const auto at = piece.place * move.place;
	const float time = float(std::fmod(seconds, 3600));
	if (!move.flame)
		// One turn a second. A blade is one of many, so faster would seem to turn back.
		return piece.thrust > 0 ? glm::rotate(at, time * 2 * float(City3D::pi), glm::vec3(0, 0, 1))
		                        : at;
	if (piece.thrust <= .12f)
		return {};
	const float wave = .5f + .25f * sin(time * 37) + .15f * sin(time * 61) + .1f * sin(time * 97);
	const float length = std::max(.05f, .75f * piece.thrust * (.9f + .2f * wave)),
	            width = .55f + .3f * piece.thrust;
	return glm::scale(glm::translate(at, glm::vec3(0, 0, move.root * (1 - length))),
	                  glm::vec3(width, width, length));
}

void Fleet::drawModel('''),
('''	const glm::mat3 upright(
	    glm::mat3(glm::vec3(1, 0, 0), glm::vec3(0, 1, 0), glm::vec3(0, 0, sqrt(2.f / 3))) *
	    glm::mat3(piece.place));
	glUniformMatrix4fv(at(surface, "place"), 1, GL_FALSE, glm::value_ptr(piece.place));
	glUniformMatrix3fv(at(surface, "upright"), 1, GL_FALSE, glm::value_ptr(upright));
''',''),
('''		if (part.level != piece.level)
			continue;
''','''		if (part.level != piece.level)
			continue;
		const auto place = placed(piece, part);
		if (!place)
			continue;
		const glm::mat3 upright(
		    glm::mat3(glm::vec3(1, 0, 0), glm::vec3(0, 1, 0), glm::vec3(0, 0, sqrt(2.f / 3))) *
		    glm::mat3(*place));
		glUniformMatrix4fv(at(surface, "place"), 1, GL_FALSE, glm::value_ptr(*place));
		glUniformMatrix3fv(at(surface, "upright"), 1, GL_FALSE, glm::value_ptr(upright));
'''),
('''			glUniformMatrix4fv(at(flat, "place"), 1, GL_FALSE, glm::value_ptr(piece.place));
			glBindVertexArray(piece.model->mesh);
			for (const auto &part : piece.model->parts)
				if (part.level == piece.level)
					glDrawElements(''','''			glBindVertexArray(piece.model->mesh);
			for (const auto &part : piece.model->parts)
			{
				if (part.level != piece.level ||
				    (part.move && piece.model->moves[part.move - 1].flame))
					continue;
				glUniformMatrix4fv(at(flat, "place"), 1, GL_FALSE,
				                   glm::value_ptr(*placed(piece, part)));
				glDrawElements('''),
('''GL_UNSIGNED_INT,
					               reinterpret_cast<void *>(intptr_t(part.first) * 4));
		}
	}
	glDisable(GL_STENCIL_TEST);''','''GL_UNSIGNED_INT,
				               reinterpret_cast<void *>(intptr_t(part.first) * 4));
			}
		}
	}
	glDisable(GL_STENCIL_TEST);'''),
('	++frames;\n','	++frames;\n	seconds = frame.seconds;\n'),
('#include <glm/gtc/type_ptr.hpp>\n','#include <glm/gtc/matrix_transform.hpp>\n#include <glm/gtc/type_ptr.hpp>\n'),
])
sub('tests/test_tile_renderer.cpp',[('OAL1\\nmodel HULL','OAL2\\nmodel HULL'),('1 0 0 0 1 0 0 0\\n"','1 0 0 0 1 0 0 0 0\\n"'),
('	object.id = "VEHICLE_1";','	object.health = 1;\n	object.id = "VEHICLE_1";')])
