#pragma once

#include "game/ui/tileview/battlerenderer.h"
#include "game/ui/tileview/explorergles.h"
#include "game/ui/tileview/groundfx.h"
#include "game/ui/tileview/groundgl.h"
#include "game/ui/tileview/live3d/effects.h"
#include "game/ui/tileview/tilerenderer.h"
#include <array>
#include <fstream>
#include <functional>
#include <glm/gtc/quaternion.hpp>
#include <glm/mat4x4.hpp>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenApoc
{
// The people, aliens and items of a battle, drawn into the ground scene. Models come from the
// pack written by tools/bake_battle_models.py. Poses follow the game's own animation state and
// nothing else: no clock of its own, no staged moves.
class People
{
  public:
	explicit People(const std::string &pack);
	People(const std::string &pack, std::streamoff offset);
	// One pose for the city's surface, shadow and cloak passes. The caller supplies the
	// active program and owns blending. An empty function asks for the classic sprite.
	using Figure = std::function<void(GLuint, const glm::vec4 &)>;
	Figure preview(const OAPreview &view, glm::vec3 &middle, float &span);
	Figure figure(const char *type, const char *action, float time, bool fraction, double scale,
	              const glm::mat4 &place);
	bool empty() const { return models.empty(); }
	// What the pack was baked from, see ground/stamps.mjs. Empty in older packs.
	std::string stamp;
	// Call from GroundCamera::actors. Marks what it drew and adds the contact shadows.
	// With `later`, from GroundCamera::riders: draw the units on lifts again, over the beam, and
	// then the cloaked units, which are drawn in that call alone. A frame for which twice() says
	// so needs both calls.
	bool draw(OABattleFrame &frame, const GroundCamera &camera, Vec2<int> size,
	          const GroundStage &stage, GroundFx &fx, bool later = false);
	static bool twice(const OABattleFrame &frame);
	// Check for a named part before suppressing its sprite. Draw it only in the actor pass.
	bool impact(const OACloud &hit, const GroundCamera &camera, bool draw);

  private:
	struct Track
	{
		int name, path, count;
		int64_t times, values;
		bool step;
	};
	struct Clip
	{
		float duration;
		std::vector<Track> tracks;
	};
	struct Node
	{
		int name, parent;
		glm::vec3 at, size;
		glm::quat turn;
	};
	struct Skin
	{
		std::vector<int> joints;
		int64_t inverse;
	};
	struct Part
	{
		std::string name;
		int level, node, skin, first, count;
		bool textured;
		float color[3], metalRough[2], glow[3], opacity;
	};
	struct Model
	{
		std::string id, kind, art;
		bool humanoid = false;
		bool alienFinale = false;
		int hands = 1;
		std::vector<Node> nodes;
		std::vector<Skin> skins;
		std::vector<Part> parts;
		std::vector<float> errors; // of each simpler level, in model units
		int level = -1;            // drawn now; one zoom serves the whole battle
		std::map<std::string, Clip> clips;
		// Of a person: the tracks of its own that replace those of a shared clip.
		std::map<std::string, Clip> turns;
		int64_t vertices = 0, indices = 0, pictures = 0;
		int vertexCount = 0, indexCount = 0, size = 0;
		// A hit can be checked before the actor pass has a GL context for upload.
		struct Data
		{
			std::vector<float> vertices;
			std::vector<uint32_t> indices;
			std::vector<uint8_t> pictures;
		};
		Data pending;
		GLuint mesh = 0;
		std::array<GLuint, 3> textures{};
		bool broken = false;
		float yaw(float facing) const;
	};
	struct Step
	{
		std::string clip;
		float time, weight; // time from 0 to 1 when `share`, else in seconds
		bool share = false;
	};
	using Pose = std::vector<glm::mat4>;
	// Who is drawn for a unit: its body and the suits on it, null where it wears none.
	struct Outfit
	{
		Model *body = nullptr;
		std::array<Model *, 5> worn{};
	};
	// The top of a lying body around its feet, one height for each square texel.
	using Relief = std::vector<float>;
	struct Lying
	{
		const OABattleUnit *unit;
		const Relief *relief;
		glm::mat4 inverse; // from the map to the body
		float base, share; // height of the floor it lies on; how far it has fallen
	};
	// A point of the skin of a left arm that the floor must not hide. It is fixed to the upper
	// arm, joint 0, or to the forearm, joint 1, and given in the space of that bone.
	struct Edge
	{
		int joint;
		glm::vec3 at;
	};
	// How high the bodies below a point of the model reach.
	using Under = std::function<float(const glm::vec3 &)>;

	std::ifstream file;
	int64_t base = 0;
	std::vector<float> floats; // the clips' data, read once
	std::unordered_map<int64_t, size_t> loaded;
	std::map<std::string, Clip> shared;
	std::map<std::string, Model> models;
	std::unordered_map<std::string, std::vector<Model *>> covers;
	std::vector<std::string> names;
	std::map<std::string, Relief> reliefs;
	// The lowest and the highest corner of a model at rest, or of one part of it.
	using Box = std::array<glm::vec3, 2>;
	std::map<std::string, Box> boxes;
	std::vector<Lying> lying; // of the frame being drawn
	std::map<std::string, std::vector<Edge>> hard;
	GLuint program = 0;
	bool solid = false; // leave out the parts that are seen through
	std::unordered_map<std::string, GLint> places;

	GLint at(const char *name);
	size_t numbers(int64_t offset, size_t count);
	Model *find(const char *type, const char *look = nullptr);
	const Clip *clip(const Model &model, const std::string &name) const;
	bool readModel(Model &model);
	bool load(Model &model);
	bool prepare();
	// `sleeve` is the armour on the left arm, where that is not the body itself, and `edges`
	// those of whatever is on that arm.
	Pose pose(const Model &model, const std::vector<Step> &steps, float lean,
	          const glm::vec3 *support, const Under &under = nullptr, float stiff = 0,
	          const Model *sleeve = nullptr, const std::vector<Edge> *edges = nullptr) const;
	std::vector<Step> steps(const OABattleUnit &unit, const Model &model, int hands,
	                        double seconds) const;
	Outfit outfit(const OABattleUnit &unit);
	glm::mat4 placed(const Model &model, int node, const Pose &pose, const Model *wearer) const;
	// Read all of a model's corners and the order that joins them.
	bool shape(const Model &model, std::vector<float> &vertices, std::vector<uint32_t> &indices);
	const std::vector<Edge> &edges(const Model &arm);
	// Call `visit` with every corner of the full model in a pose, or of its one part `only`.
	void corners(const Model &model, const Pose &pose, const char *only, const Model *wearer,
	             const std::function<void(const glm::vec3 &)> &visit, int level = 0);
	const Relief &relief(const OABattleUnit &unit, const Outfit &outfit);
	const Box &box(const Model &model, const Pose &pose, const char *only, int level = 0);
	void render(Model &model, const Pose &pose, const glm::mat4 &place, float opacity,
	            const char *only = nullptr, const Model *wearer = nullptr, GLuint city = 0,
	            glm::vec3 tint = glm::vec3(1));
	static std::vector<Step> finale(double seconds, bool left);
	// Without `show` nothing of the unit is drawn but its shadow.
	bool person(OABattleUnit &unit, const GroundCamera &camera, double seconds, GroundFx &fx,
	            bool leftWing, bool show);
	// `piece` is OABattleItem::piece. What lies on the ground is turned onto its side.
	bool item(const char *type, int piece, const glm::mat4 &place, float opacity, bool lying,
	          OABattleUnit *holder = nullptr, bool show = true);
};
} // namespace OpenApoc
