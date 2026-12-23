#pragma once

#include "game/ui/tileview/citymesh.h"
#include "game/ui/tileview/tilerenderer.h"
#include <GLES3/gl3.h>
#include <fstream>
#include <glm/mat4x4.hpp>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenApoc
{
// Vehicles, their equipment and classic pictures, drawn into the live city. Models come
// from the pack written by tools/bake_live3d.py. Call draw() with the city's context.
class Fleet
{
  public:
	explicit Fleet(const std::string &pack);
	bool draw(OASceneFrame &frame);
	bool empty() const { return models.empty(); }

  private:
	struct Part
	{
		int level;
		float error;
		int first, count;
		bool textured;
		float color[3], metalRough[2], glow[3];
	};
	struct Slot
	{
		bool hidden;
		glm::mat4 place;
	};
	struct Model
	{
		int64_t vertices = 0, indices = 0, pixels = 0;
		int vertexCount = 0, indexCount = 0, size = 0;
		std::vector<Part> parts;
		std::map<int, Slot> slots;
		GLuint mesh = 0;
		// Small pictures stay loaded. Full ones are only for close views.
		std::array<GLuint, 3> small{}, full{};
		float lowest = 0; // below the origin, in library units
		int lastClose = 0;
		bool broken = false;
	};
	struct Piece
	{
		Model *model;
		glm::mat4 place;
		int level;
	};

	std::ifstream file;
	std::streamoff start = 0;
	std::unordered_map<std::string, Model> models;
	std::unordered_map<uint64_t, std::pair<GLuint, int>> pictures; // texture and last frame
	GLuint surface = 0, flat = 0, plain = 0;
	int frames = 0;

	bool prepare();
	bool load(Model &model);
	bool loadPictures(Model &model, std::array<GLuint, 3> &to, int limit);
	Model *find(const char *type);
	bool assemble(const OASceneObject &object, double scale, std::vector<Piece> &pieces);
	void drawModel(const Piece &piece, double scale);
	void drawSprite(const OASceneObject &object, const OASceneFrame &frame);
};
} // namespace OpenApoc
