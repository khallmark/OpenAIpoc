#pragma once

#include "game/ui/tileview/citylight.h"
#include "game/ui/tileview/tilerenderer.h"
#include <GLES3/gl3.h>
#include <fstream>
#include <glm/mat4x4.hpp>
#include <map>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenApoc
{
// The upward faces of the drawn city, to set wheels on. The ramps and bridges that the
// player sees are smoother than the blocks which the game drives on.
class Ground
{
  public:
	explicit Ground(const CityMesh &mesh);
	// The highest one within reach of a wheel at this height.
	std::optional<float> height(Vec3<double> point) const;

  private:
	const std::vector<City3D::Instance> &items;
	std::vector<std::vector<int>> cells; // instances over each tile
};

// Vehicles, their equipment and classic pictures, drawn into the live city. Models come
// from the pack written by tools/bake_live3d.py. Call draw() with the city's context.
class Fleet
{
  public:
	explicit Fleet(const std::string &pack);
	// The camera is the city's. Without a light, use the viewer's fixed one.
	bool draw(OASceneFrame &frame, const CityCamera &camera, const CityLight *light,
	          const Ground &ground);
	bool empty() const { return models.empty(); }

  private:
	struct Part
	{
		int level;
		float error;
		int first, count;
		bool textured;
		float color[3], metalRough[2], glow[3];
		int move; // one past its index, or zero
	};
	// A fan turns about its Z axis. A flame grows from its root on it.
	struct Move
	{
		bool flame;
		float root;
		glm::mat4 place;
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
		std::vector<Move> moves;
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
		float thrust;
	};

	std::ifstream file;
	std::streamoff start = 0;
	std::unordered_map<std::string, Model> models;
	std::unordered_map<uint64_t, std::pair<GLuint, int>> pictures; // texture and last frame
	GLuint surface = 0, flat = 0, plain = 0;
	int frames = 0;
	double seconds = 0;

	bool prepare();
	bool load(Model &model);
	bool loadPictures(Model &model, std::array<GLuint, 3> &to, int limit);
	Model *find(const std::string &type);
	// Where a part is now, or nothing if it does not show.
	std::optional<glm::mat4> placed(const Piece &piece, const Part &part) const;
	bool assemble(const OASceneObject &object, double scale, const Ground &ground,
	              std::vector<Piece> &pieces, glm::vec3 &floor);
	void setLight(const OASceneFrame &frame, const CityLight *light);
	void drawModel(const Piece &piece, double scale);
	void drawSprite(const OASceneObject &object, const OASceneFrame &frame);
};
} // namespace OpenApoc
