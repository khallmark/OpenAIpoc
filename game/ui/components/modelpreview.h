#pragma once

#include "game/ui/tileview/tilerenderer.h"
#include "library/sp.h"
#include "library/strings.h"
#include "library/vec.h"
#include <array>
#include <map>

namespace OpenApoc
{
class Image;
class RGBImage;
class Agent;
class Event;
class Form;
class Vehicle;
class VehicleType;

// A form owns the renderer and keeps the returned background until the equipment changes.
class ModelPreview
{
	void *library = nullptr, *instance = nullptr;
	const OAModelPreviewV1 *api = nullptr;
	UString type, look;
	std::map<int, UString> mounts;
	std::array<UString, 5> armour;
	std::array<UString, 2> hands;
	std::array<int, 2> pieces{};
	bool tactical = false, available = false, inspecting = false, dragging = false;
	float yaw = 0, pitch = 0, zoom = 1;
	Vec2<int> last{};
	std::map<int64_t, Vec2<int>> fingers;
	sp<Image> enlarged;
	sp<RGBImage> draw(Vec2<unsigned> size, bool equipment);
	sp<Image> compose(sp<Image> original, bool equipment);
	void reset();

  public:
	ModelPreview() = default;
	ModelPreview(const ModelPreview &) = delete;
	ModelPreview &operator=(const ModelPreview &) = delete;
	~ModelPreview();
	void clear();
	sp<Image> agent(const Agent &agent);
	sp<Image> article(sp<Image> original, const UString &id, bool battle);
	bool event(Event *e, const Form &form);
	void render(const Form &form);
	sp<Image> background(sp<Image> original, const UString &id, const VehicleType &type,
	                     const Vehicle *vehicle = nullptr);
};
} // namespace OpenApoc
