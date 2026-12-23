#include "game/ui/tileview/live3d/fleet.h"
#include "game/ui/tileview/citygl.h"
#include "game/ui/tileview/explorergl.h"
#include "modelshaders.h"
#include <algorithm>
#include <cmath>
#include <glm/glm.hpp>
#include <glm/gtc/matrix_transform.hpp>
#include <glm/gtc/type_ptr.hpp>
#include <iostream>
#include <sstream>

namespace OpenApoc
{
namespace
{
// Texture units left free by the city pass, which keeps its sun map on 2.
constexpr int SUN = 2, BASE = 11, SURFACE = 12, BUMPS = 15;
constexpr int SMALL_PICTURE = 128;
constexpr int CLOSE_MODELS = 8;
// Where the simpler shape would show: its error in pixels.
constexpr double VISIBLE_ERROR = .75;

GLint at(GLuint program, const char *name) { return glGetUniformLocation(program, name); }

void setCamera(GLuint program, const OASceneFrame &frame, const CityCamera &camera,
               const CityLight *light)
{
	const double yaw = frame.yaw * City3D::pi / 180, pitch = frame.pitch * City3D::pi / 180;
	const auto toSun = light ? light->toSun : Vec3<float>{-1, .5, 1};
	const auto shadow = light ? light->shadow : Vec3<float>{0, 0, 0};
	glUseProgram(program);
	glUniform3f(at(program, "toSun"), toSun.x, toSun.y, toSun.z);
	glUniform1f(at(program, "evening"), light ? light->direction * light->direction : -1);
	glUniform3f(at(program, "localShadow"), shadow.x, shadow.y, shadow.z);
	glUniform3f(at(program, "center"), camera.center.x, camera.center.y, camera.center.z);
	glUniform4f(at(program, "angle"), cos(yaw), sin(yaw), sin(pitch), sqrt(2. / 3) * cos(pitch));
	glUniform2f(at(program, "scale"), 2 * frame.scale / frame.city.width,
	            2 * frame.scale / frame.city.height);
}
} // namespace

Ground::Ground(const CityMesh &mesh) : items(mesh.scene.instances), cells(10000)
{
	for (size_t i = 0; i < items.size(); i++)
	{
		const auto &item = items[i];
		const auto cell = [&](double v) { return clamp(int(std::floor(v / 32)), 0, 99); };
		for (int y = cell(item.center.y - item.radius); y <= cell(item.center.y + item.radius); y++)
			for (int x = cell(item.center.x - item.radius); x <= cell(item.center.x + item.radius);
			     x++)
				cells[y * 100 + x].push_back(int(i));
	}
}

std::optional<float> Ground::height(Vec3<double> point) const
{
	std::optional<float> best;
	if (point.x < 0 || point.y < 0 || point.x >= 3200 || point.y >= 3200)
		return best;
	for (int i : cells[int(point.y) / 32 * 100 + int(point.x) / 32])
	{
		const auto &item = items[i];
		// Into the shape's own axes, so that only the face that is hit needs turning.
		const auto flat =
		    City3D::turn(point.x - item.center.x, point.y - item.center.y, 4 - (item.rotation & 3));
		for (const auto &quad : item.model->quads)
			for (int j : {1, 2})
			{
				const auto &a = quad.points[0];
				const auto b = quad.points[j] - a, c = quad.points[j + 1] - a;
				const double area = b.x * c.y - b.y * c.x;
				const auto normal = glm::cross(b, c);
				// Steeper than a ramp is a kerb or a wall.
				if (std::abs(area) < 1e-6 || std::abs(area) < .7 * glm::length(normal))
					continue;
				const double x = flat.x - a.x, y = flat.y - a.y;
				const double u = (x * c.y - y * c.x) / area, v = (b.x * y - b.y * x) / area;
				if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6)
					continue;
				const double z = item.center.z + a.z + u * b.z + v * c.z;
				if (z > point.z - 12 && z < point.z + 10 && (!best || z > *best))
					best = float(z);
			}
	}
	return best;
}

Fleet::Fleet(const std::string &pack) : file(pack, std::ios::binary)
{
	std::string line;
	if (!std::getline(file, line) || line != "OAL2")
		return;
	Model *model = nullptr;
	bool good = true;
	while (good && std::getline(file, line) && !line.empty())
	{
		std::istringstream row(line);
		std::string kind;
		row >> kind;
		if (kind == "model")
		{
			std::string key;
			row >> key;
			model = &models[key];
			*model = {};
			row >> model->vertices >> model->vertexCount >> model->indices >> model->indexCount >>
			    model->pixels >> model->size;
			good = model->vertices >= 0 && model->indices >= 0 && model->pixels >= 0 &&
			       model->vertexCount > 0 && model->vertexCount < 1 << 20 &&
			       model->indexCount > 0 && model->indexCount < 1 << 22 && model->size >= 0 &&
			       model->size <= 4096;
		}
		else if (kind == "part" && model)
		{
			Part p;
			row >> p.level >> p.error >> p.first >> p.count >> p.textured >> p.color[0] >>
			    p.color[1] >> p.color[2] >> p.metalRough[0] >> p.metalRough[1] >> p.glow[0] >>
			    p.glow[1] >> p.glow[2] >> p.move;
			good = p.move >= 0 && p.move <= int(model->moves.size()) && p.first >= 0 &&
			       p.count >= 0 && p.first + p.count <= model->indexCount;
			model->parts.push_back(p);
		}
		else if (kind == "slot" && model)
		{
			int number;
			Slot slot;
			row >> number >> slot.hidden;
			for (int i = 0; i < 16; i++)
				row >> glm::value_ptr(slot.place)[i];
			model->slots[number] = slot;
		}
		else if (kind == "move" && model)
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
		good = good && bool(row);
	}
	start = file.tellg();
	if (!good || !file)
	{
		std::cerr << "Live 3D: unusable model pack " << pack << '\n';
		models.clear();
	}
}

bool Fleet::prepare()
{
	if (surface)
		return true;
	surface = ExplorerGL::link(modelVertex, modelFragment);
	flat = ExplorerGL::link(flatVertex, flatFragment);
	if (!surface || !flat)
		return false;
	glGenVertexArrays(1, &plain);
	glUseProgram(surface);
	for (auto [name, unit] :
	     {std::pair{"sunDepth", SUN}, {"base", BASE}, {"surface", SURFACE}, {"bumps", BUMPS}})
		glUniform1i(at(surface, name), unit);
	glUniform3f(at(surface, "squash"), 1, 1, sqrt(2. / 3));
	glUniform1i(at(surface, "ortho"), 1);
	const glm::mat4 same(1);
	glUniformMatrix4fv(at(surface, "local"), 1, GL_FALSE, glm::value_ptr(same));
	glUseProgram(flat);
	glUniform1i(at(flat, "picture"), BASE);
	return glGetError() == GL_NO_ERROR;
}

bool Fleet::load(Model &model)
{
	if (model.mesh)
		return true;
	if (model.broken)
		return false;
	std::vector<float> vertices(size_t(model.vertexCount) * 8);
	std::vector<uint32_t> indices(model.indexCount);
	file.clear();
	file.seekg(start + model.vertices);
	file.read(reinterpret_cast<char *>(vertices.data()), vertices.size() * 4);
	file.seekg(start + model.indices);
	file.read(reinterpret_cast<char *>(indices.data()), indices.size() * 4);
	auto last = std::max_element(indices.begin(), indices.end());
	if (!file || *last >= uint32_t(model.vertexCount) ||
	    !loadPictures(model, model.small, SMALL_PICTURE))
	{
		model.broken = true;
		std::cerr << "Live 3D: unreadable model\n";
		return false;
	}
	for (size_t i = 1; i < vertices.size(); i += 8)
		model.lowest = std::min(model.lowest, vertices[i]);
	GLuint buffers[2];
	glGenVertexArrays(1, &model.mesh);
	glBindVertexArray(model.mesh);
	glGenBuffers(2, buffers);
	glBindBuffer(GL_ARRAY_BUFFER, buffers[0]);
	glBufferData(GL_ARRAY_BUFFER, vertices.size() * 4, vertices.data(), GL_STATIC_DRAW);
	glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffers[1]);
	glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.size() * 4, indices.data(), GL_STATIC_DRAW);
	for (int i = 0; i < 3; i++)
	{
		glEnableVertexAttribArray(i);
		glVertexAttribPointer(i, i < 2 ? 3 : 2, GL_FLOAT, GL_FALSE, 32,
		                      reinterpret_cast<void *>(intptr_t(i * 12)));
	}
	glBindVertexArray(0);
	return true;
}

// Read each picture's levels from `limit` pixels down.
bool Fleet::loadPictures(Model &model, std::array<GLuint, 3> &to, int limit)
{
	if (!model.size)
		return true;
	int64_t offset = start + model.pixels;
	std::vector<char> pixels;
	glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
	glActiveTexture(GL_TEXTURE0 + BASE);
	glGenTextures(3, to.data());
	for (int i = 0; i < 3; i++)
	{
		glBindTexture(GL_TEXTURE_2D, to[i]);
		int level = 0;
		for (int side = i ? model.size / 2 : model.size; side; side /= 2)
		{
			const int64_t bytes = int64_t(side) * side * 3;
			if (side <= limit)
			{
				pixels.resize(bytes);
				file.seekg(offset);
				if (!file.read(pixels.data(), bytes))
					return false;
				glTexImage2D(GL_TEXTURE_2D, level++, i ? GL_RGB8 : GL_SRGB8, side, side, 0, GL_RGB,
				             GL_UNSIGNED_BYTE, pixels.data());
			}
			offset += bytes;
		}
		glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, level - 1);
		glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR);
	}
	glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
	return glGetError() == GL_NO_ERROR;
}

Fleet::Model *Fleet::find(const std::string &type)
{
	auto found = models.find(type);
	return found != models.end() && load(found->second) ? &found->second : nullptr;
}

// Put the hull and everything on its open mounts together. An item without a model or a
// socket fails the whole craft: a hull with the wrong equipment would be a lie.
// The floor under it is a plane: slopes along X and Y, and the height at the map's corner.
bool Fleet::assemble(const OASceneObject &object, double scale, const Ground &ground,
                     std::vector<Piece> &pieces, glm::vec3 &floor)
{
	auto hull = object.type ? find(object.type) : nullptr;
	if (hull && object.health < .5f)
		if (auto damaged = find(object.type + std::string(":damaged")))
			hull = damaged;
	if (!hull)
		return false;
	auto level = [scale](const Model &model)
	{
		int best = 0;
		for (const auto &part : model.parts)
			if (part.error * scale <= VISIBLE_ERROR)
				best = std::max(best, part.level);
		return best;
	};
	// Library axes: X to port, Y up and the nose along Z. See craft.js.
	const float a = object.facing + float(City3D::pi), u = cos(a), v = sin(a);
	const float c = cos(object.bank), s = sin(object.bank);
	const float r = sqrt(1.5f);
	float z = object.position[2], pitch = object.pitch, under = object.shadow;
	floor = {0, 0, under};
	if (object.road)
	{
		// Stand on what is drawn below the front and the back.
		constexpr double reach = 6;
		const Vec3<double> middle{object.position[0], object.position[1], z},
		    ahead{-v * reach, u * reach, 0};
		const auto front = ground.height(middle + ahead), back = ground.height(middle - ahead),
		           here = ground.height(middle);
		if (front && back)
		{
			const float slope = (*front - *back) / float(2 * reach);
			under = (*front + *back) / 2;
			// Over a crest the middle carries the car.
			if (here)
				under = std::max(under, *here);
			pitch = std::atan2(slope / r, 1.f);
			floor = {-v * slope, u * slope, 0};
			floor.z = under - floor.x * object.position[0] - floor.y * object.position[1];
		}
		else if (here)
			floor.z = under = *here;
	}
	if (under >= 0)
		z = std::max(object.road ? 0.f : z, under + .4f - hull->lowest * r);
	const float b = cos(pitch), t = sin(pitch);
	const glm::mat4 place(u * c - v * s * t, v * c + u * s * t, -s * b * r, 0, //
	                      u * s + v * c * t, v * s - u * c * t, c * b * r, 0,  //
	                      -v * b, u * b, t * r, 0,                             //
	                      object.position[0], object.position[1], z, 1);
	const auto before = pieces.size();
	pieces.push_back({hull, place, level(*hull), object.thrust});
	for (int i = 0; i < object.mountCount; i++)
	{
		auto slot = hull->slots.find(object.mounts[i].slot);
		if (slot != hull->slots.end() && slot->second.hidden)
			continue;
		auto item = slot != hull->slots.end() ? find(object.mounts[i].type) : nullptr;
		if (!item)
		{
			pieces.resize(before);
			return false;
		}
		pieces.push_back({item, place * slot->second.place, level(*item), object.thrust});
	}
	return true;
}

// See pose() in models/effects.js.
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

void Fleet::drawModel(const Piece &piece, double scale)
{
	auto &model = *piece.model;
	auto *textures = &model.small;
	// At this size the small picture would blur.
	if (scale > 3 && model.size > SMALL_PICTURE)
	{
		if (!model.full[0] && !loadPictures(model, model.full, model.size))
		{
			glDeleteTextures(3, model.full.data());
			model.full = {};
		}
		if (model.full[0])
		{
			model.lastClose = frames;
			textures = &model.full;
		}
	}
	const int units[] = {BASE, SURFACE, BUMPS};
	for (int i = 0; i < 3; i++)
	{
		glActiveTexture(GL_TEXTURE0 + units[i]);
		glBindTexture(GL_TEXTURE_2D, (*textures)[i]);
	}
	glBindVertexArray(model.mesh);
	for (const auto &part : model.parts)
	{
		if (part.level != piece.level)
			continue;
		const auto place = placed(piece, part);
		if (!place)
			continue;
		const glm::mat3 upright(
		    glm::mat3(glm::vec3(1, 0, 0), glm::vec3(0, 1, 0), glm::vec3(0, 0, sqrt(2.f / 3))) *
		    glm::mat3(*place));
		glUniformMatrix4fv(at(surface, "place"), 1, GL_FALSE, glm::value_ptr(*place));
		glUniformMatrix3fv(at(surface, "upright"), 1, GL_FALSE, glm::value_ptr(upright));
		glUniform4f(at(surface, "color"), part.color[0], part.color[1], part.color[2], 1);
		glUniform2fv(at(surface, "metalRough"), 1, part.metalRough);
		glUniform3fv(at(surface, "glow"), 1, part.glow);
		glUniform1i(at(surface, "textured"), part.textured);
		glUniform1i(at(surface, "bumpy"), part.textured);
		glDrawElements(GL_TRIANGLES, part.count, GL_UNSIGNED_INT,
		               reinterpret_cast<void *>(intptr_t(part.first) * 4));
	}
}

void Fleet::drawSprite(const OASceneObject &object, const OASceneFrame &frame)
{
	const auto &sprite = object.sprite;
	auto &[texture, used] = pictures[sprite.key];
	glActiveTexture(GL_TEXTURE0 + BASE);
	if (!texture)
	{
		glGenTextures(1, &texture);
		glBindTexture(GL_TEXTURE_2D, texture);
		glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, sprite.width, sprite.height, 0, GL_RGBA,
		             GL_UNSIGNED_BYTE, sprite.rgba);
		for (auto filter : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER})
			glTexParameteri(GL_TEXTURE_2D, filter, GL_NEAREST);
		for (auto axis : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T})
			glTexParameteri(GL_TEXTURE_2D, axis, GL_CLAMP_TO_EDGE);
	}
	glBindTexture(GL_TEXTURE_2D, texture);
	used = frames;
	glm::mat4 place(1);
	place[3] = {object.position[0], object.position[1], object.position[2], 1};
	const double zoom = frame.scale / sqrt(2.);
	const double x = 2 * zoom / frame.city.width, y = -2 * zoom / frame.city.height;
	glUniformMatrix4fv(at(flat, "place"), 1, GL_FALSE, glm::value_ptr(place));
	glUniform4f(at(flat, "quad"), sprite.x * x, sprite.y * y, sprite.width * x, sprite.height * y);
	glUniform4f(at(flat, "tint"), object.tint[0] / 255.f, object.tint[1] / 255.f,
	            object.tint[2] / 255.f, object.tint[3] / 255.f);
	glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
}

void Fleet::setLight(const OASceneFrame &frame, const CityLight *light)
{
	// The fixed light of the viewer's city, or what craftLight() makes of the scene's. See
	// craft.js.
	Vec3<float> sun{-.539, .27, .798}, sunColor{1.8, 1.7, 1.55}, sky{.34, .4, .48},
	    ground{.12, .115, .11};
	if (light)
	{
		const auto linear = [](Vec3<float> c)
		{ return Vec3<float>{std::pow(c.x, 2.2f), std::pow(c.y, 2.2f), std::pow(c.z, 2.2f)}; };
		sun = light->sun;
		sky = linear(light->sky);
		sunColor = linear(light->sky + light->sunColor) - sky;
		ground = sky * .38f + Vec3<float>{.075, .058, .036} * light->night;
		CityGL::nearby(surface, *light);
	}
	else
		glUniform1i(at(surface, "nearbyCount"), 0);
	for (auto [name, value] :
	     {std::pair{"sun", sun}, {"sunColor", sunColor}, {"sky", sky}, {"ground", ground}})
		glUniform3f(at(surface, name), value.x, value.y, value.z);
	glUniform1i(at(surface, "staged"), light != nullptr);
	glUniform1i(at(surface, "dusk"), !light && frame.city.dusk);
	glUniform1f(at(surface, "night"), light ? light->night : 0);
	glUniform1f(at(surface, "wet"), light && light->wet);
	glUniform3f(at(surface, "focus"), frame.center[0], frame.center[1], frame.center[2]);
}

bool Fleet::draw(OASceneFrame &frame, const CityCamera &camera, const CityLight *light,
                 const Ground &ground)
{
	if (!prepare())
		return false;
	++frames;
	seconds = frame.seconds;
	std::vector<Piece> pieces;
	// One past each craft's last piece, and the plane below it.
	std::vector<std::pair<size_t, glm::vec3>> shadows;
	std::vector<const OASceneObject *> sprites;
	for (int i = 0; i < frame.objectCount; i++)
	{
		auto &object = frame.objects[i];
		glm::vec3 floor;
		if (assemble(object, frame.scale, ground, pieces, floor))
		{
			object.drawn = OA_DRAWN_MODEL;
			if (object.shadow < 0 && !object.road)
				floor.z = NAN;
			shadows.emplace_back(pieces.size(), floor);
		}
		else if (object.sprite.rgba)
		{
			object.drawn = OA_DRAWN_SPRITE;
			sprites.push_back(&object);
		}
	}

	setCamera(surface, frame, camera, light);
	setLight(frame, light);
	const double yaw = frame.yaw * City3D::pi / 180, pitch = frame.pitch * City3D::pi / 180;
	glUniform3f(at(surface, "eye"), cos(yaw) * cos(pitch), sin(yaw) * cos(pitch), sin(pitch));
	glDisable(GL_CULL_FACE);
	for (const auto &piece : pieces)
		drawModel(piece, frame.scale);

	// Shadows and pictures leave the shapes below them as they are.
	const GLenum colourOnly[] = {GL_COLOR_ATTACHMENT0, GL_NONE};
	if (light)
		glDrawBuffers(2, colourOnly);
	setCamera(flat, frame, camera, light);
	glUniform1i(at(flat, "sprite"), 0);
	glUniform4f(at(flat, "tint"), 0, 0, 0,
	            light             ? .42f - .2f * light->night
	            : frame.city.dusk ? .25f
	                              : .38f);
	glEnable(GL_BLEND);
	glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
	glDepthMask(GL_FALSE);
	// Darken each pixel of the ground once, however many triangles fall on it.
	glClear(GL_STENCIL_BUFFER_BIT);
	glEnable(GL_STENCIL_TEST);
	glStencilFunc(GL_EQUAL, 0, 255);
	glStencilOp(GL_KEEP, GL_KEEP, GL_INCR);
	size_t next = 0;
	for (auto [end, floor] : shadows)
	{
		glUniform3fv(at(flat, "ground"), 1, glm::value_ptr(floor));
		for (; next < end; next++)
		{
			const auto &piece = pieces[next];
			if (std::isnan(floor.z))
				continue;
			glBindVertexArray(piece.model->mesh);
			for (const auto &part : piece.model->parts)
			{
				if (part.level != piece.level ||
				    (part.move && piece.model->moves[part.move - 1].flame))
					continue;
				glUniformMatrix4fv(at(flat, "place"), 1, GL_FALSE,
				                   glm::value_ptr(*placed(piece, part)));
				glDrawElements(GL_TRIANGLES, part.count, GL_UNSIGNED_INT,
				               reinterpret_cast<void *>(intptr_t(part.first) * 4));
			}
		}
	}
	glDisable(GL_STENCIL_TEST);

	glUniform1i(at(flat, "sprite"), 1);
	glBindVertexArray(plain);
	for (auto sprite : sprites)
		drawSprite(*sprite, frame);
	glDepthMask(GL_TRUE);
	glDisable(GL_BLEND);

	// Animations and palette changes leave pictures behind.
	for (auto it = pictures.begin(); it != pictures.end();)
	{
		if (frames - it->second.second > 300)
		{
			glDeleteTextures(1, &it->second.first);
			it = pictures.erase(it);
		}
		else
			++it;
	}
	std::vector<Model *> close;
	for (auto &[key, model] : models)
		if (model.full[0])
			close.push_back(&model);
	std::sort(close.begin(), close.end(),
	          [](auto a, auto b) { return a->lastClose > b->lastClose; });
	for (size_t i = CLOSE_MODELS; i < close.size(); i++)
		if (close[i]->lastClose != frames)
		{
			glDeleteTextures(3, close[i]->full.data());
			close[i]->full = {};
		}
	return glGetError() == GL_NO_ERROR;
}
} // namespace OpenApoc
