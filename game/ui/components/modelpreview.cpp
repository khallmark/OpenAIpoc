#include "game/ui/components/modelpreview.h"
#include "forms/form.h"
#include "forms/ui.h"
#include "framework/data.h"
#include "framework/event.h"
#include "framework/font.h"
#include "framework/framework.h"
#include "framework/image.h"
#include "framework/keycodes.h"
#include "framework/renderer.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vequipment.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/agenttype.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/ui/tileview/tileplugin.h"
#include <SDL_loadso.h>
#include <algorithm>
#include <cmath>

namespace OpenApoc
{
ModelPreview::~ModelPreview()
{
	if (instance)
		api->destroy(instance);
	if (library)
		SDL_UnloadObject(library);
}

void ModelPreview::reset()
{
	yaw = pitch = 0;
	zoom = 1;
	enlarged.reset();
}

void ModelPreview::clear()
{
	reset();
	available = inspecting = dragging = tactical = false;
	fingers.clear();
	look.clear();
	mounts.clear();
	armour = {};
	hands = {};
	pieces = {};
}

sp<RGBImage> ModelPreview::draw(Vec2<unsigned> size, bool equipment)
{
	if (TilePlugin::chosen().empty())
		return nullptr;
	if (!library)
	{
		UString path;
		library = TilePlugin::open(path);
		if (!library)
			return nullptr;
		auto entry = reinterpret_cast<decltype(&openapoc_model_preview_v1)>(
		    SDL_LoadFunction(library, "openapoc_model_preview_v1"));
		api = entry ? entry() : nullptr;
		if (api && api->create && api->destroy && api->draw)
			instance = api->create(path.c_str());
	}
	if (!instance)
		return nullptr;
	OAPreview view{};
	view.type = type.c_str();
	view.look = tactical ? look.c_str() : nullptr;
	view.equipment = equipment;
	view.yaw = tactical ? (equipment ? -100 : -115 + yaw) : (equipment ? 90 : -24 + yaw);
	view.pitch =
	    equipment ? (tactical ? 0 : 124) : std::clamp(pitch + (tactical ? 5 : 24), -89.f, 89.f);
	view.zoom = zoom;
	std::vector<OAMount> kit;
	for (auto &[slot, item] : mounts)
		kit.push_back({item.c_str(), slot, -1});
	view.mounts = kit.data();
	view.count = int(kit.size());
	for (size_t i = 0; i < armour.size(); ++i)
		if (!armour[i].empty())
			view.armour[i] = armour[i].c_str();
	for (size_t i = 0; i < hands.size(); ++i)
	{
		if (!hands[i].empty())
			view.hands[i] = hands[i].c_str();
		view.piece[i] = pieces[i];
	}
	std::vector<Colour> pixels(size.x * size.y);
	if (!api->draw(instance, &view, size.x, size.y, reinterpret_cast<uint8_t *>(pixels.data())))
		return nullptr;
	auto result = mksp<RGBImage>(size);
	RGBImageLock lock(result);
	bool visible = false;
	for (unsigned y = 0; y < size.y; y++)
		for (unsigned x = 0; x < size.x; x++)
		{
			const auto &p = pixels[y * size.x + x];
			visible |= p.a != 0;
			const int grid = equipment && (x % 16 == 0 || y % 16 == 13) ? 10 : 0;
			const int blue = 100 + grid + 32 * (size.y - y) / size.y;
			const int fade = 255 - p.a;
			const bool green = equipment && tactical;
			lock.set({x, y}, Colour(p.r + (green ? 53 : 0) * fade / 255,
			                        p.g + (green ? 68 + grid : blue * 2 / 3) * fade / 255,
			                        p.b + (green ? 29 : blue) * fade / 255));
		}
	available = visible;
	return visible ? result : nullptr;
}

sp<Image> ModelPreview::agent(const Agent &agent)
{
	clear();
	type = agent.type.id;
	if (type != "AGENTTYPE_X-COM_AGENT_HUMAN" && type != "AGENTTYPE_X-COM_AGENT_HYBRID" &&
	    type != "AGENTTYPE_X-COM_AGENT_ANDROID")
		return nullptr;
	tactical = true;
	const auto &packs = agent.type->image_packs;
	if (size_t(agent.appearance) < packs.size())
		for (auto part : {BodyPart::Body, BodyPart::Helmet})
			if (auto pack = packs[agent.appearance].find(part);
			    pack != packs[agent.appearance].end())
				look += pack->second.id + " ";
	constexpr std::array suit{BodyPart::Body, BodyPart::Helmet, BodyPart::LeftArm,
	                          BodyPart::RightArm, BodyPart::Legs};
	for (size_t i = 0; i < suit.size(); i++)
		if (auto item = agent.getFirstItemInSlot(AgentType::getArmorSlotType(suit[i])))
			armour[i] = item->type.id;
	for (int i = 0; i < 2; i++)
		if (auto item = agent.getFirstItemInSlot(
		        i ? EquipmentSlotType::LeftHand : EquipmentSlotType::RightHand, false))
		{
			hands[i] = item->type.id;
			if (item->type->type == AEquipmentType::Type::Armor)
				pieces[i] =
				    int(std::find(suit.begin(), suit.end(), item->type->body_part) - suit.begin()) +
				    1;
		}
	return draw({96, 208}, true);
}

sp<Image> ModelPreview::article(sp<Image> original, const UString &id, bool battle)
{
	clear();
	type = id;
	tactical = battle;
	return compose(original, false);
}

sp<Image> ModelPreview::background(sp<Image> original, const UString &id,
                                   const VehicleType &vehicleType, const Vehicle *vehicle)
{
	clear();
	type = id;
	auto mount = [&](Vec2<int> position, const UString &item)
	{
		int slot = 0;
		for (auto &place : vehicleType.equipment_layout_slots)
		{
			if (place.bounds.within(position))
			{
				if (place.type != EquipmentSlotType::VehicleGeneral)
					mounts[slot] = item;
				return true;
			}
			++slot;
		}
		return false;
	};
	if (vehicle)
	{
		for (auto &item : vehicle->equipment)
			if (!mount(item->equippedPosition, item->type.id))
				return original;
		// Only replace a wireframe when the projected sockets match its drop targets.
		if (id != "VEHICLETYPE_VALKYRIE_INTERCEPTOR")
		{
			enlarged = draw({640, 438}, false);
			return original;
		}
	}
	else
		for (auto &[position, item] : vehicleType.initial_equipment_list)
			if (!mount(position, item.id))
				return original;
	return compose(original, vehicle != nullptr);
}

sp<Image> ModelPreview::compose(sp<Image> original, bool equipment)
{
	if (!original || original->size != Vec2<unsigned>{640, 480} || TilePlugin::chosen().empty())
		return original;
	auto plate = std::dynamic_pointer_cast<RGBImage>(
	    equipment ? original : fw().data->loadImage("ui/ufopaediablank.png"));
	if (!plate || plate->size != original->size)
		return original;
	// The Valkyrie wireframe extends beyond PAPER_DOLL. Article art extends behind text.
	auto image = draw(equipment ? Vec2<unsigned>{258, 315} : Vec2<unsigned>{329, 420}, equipment);
	if (!image)
		return original;
	auto result = mksp<RGBImage>(plate->size);
	RGBImage::blit(plate, result);
	RGBImage::blit(image, result, {0, 0},
	               equipment ? Vec2<unsigned>{192, 39} : Vec2<unsigned>{2, 60});
	return result;
}

bool ModelPreview::event(Event *e, const Form &form)
{
	if (!available)
		return false;
	const int scale = fw().uiGetScale();
	if (e->type() == EVENT_WINDOW_DEACTIVATE)
	{
		dragging = false;
		fingers.clear();
	}
	if (inspecting && e->type() == EVENT_KEY_DOWN)
	{
		if (e->keyboard().KeyCode == SDLK_ESCAPE)
			inspecting = dragging = false;
		if (e->keyboard().KeyCode == SDLK_r)
			reset();
		return true;
	}
	if (inspecting && (e->type() == EVENT_FINGER_DOWN || e->type() == EVENT_FINGER_MOVE ||
	                   e->type() == EVENT_FINGER_UP))
	{
		const auto &f = e->finger();
		auto distance = [&]()
		{
			auto d = fingers.begin()->second - fingers.rbegin()->second;
			return std::hypot(float(d.x), float(d.y));
		};
		if (e->type() == EVENT_FINGER_UP)
			fingers.erase(f.Id);
		else
		{
			float before = fingers.size() == 2 ? distance() : 0;
			fingers[f.Id] = {f.X, f.Y};
			if (fingers.size() == 2 && before > 1)
			{
				dragging = false;
				zoom = std::clamp(zoom * distance() / before, .5f, 3.f);
				enlarged.reset();
			}
		}
		return true;
	}
	if (e->type() < EVENT_MOUSE_DOWN || e->type() > EVENT_MOUSE_SCROLL)
		return inspecting && e->type() == EVENT_FORM_INTERACTION;
	const auto &mouse = e->mouse();
	const auto pos = (Vec2<int>{mouse.X, mouse.Y} - form.getLocationOnScreen()) / scale;
	if (!inspecting)
	{
		if (e->type() != EVENT_MOUSE_DOWN || pos.x < 426 || pos.x >= 504 || pos.y < 4 ||
		    pos.y >= 34)
			return false;
		fingers.clear();
		inspecting = true;
		if (yaw || pitch || zoom != 1)
			reset();
		return true;
	}
	if (e->type() == EVENT_MOUSE_DOWN && fingers.size() < 2)
	{
		if (pos.y >= 440 && pos.y < 478 && pos.x >= 320 && pos.x < 620)
		{
			if (pos.x >= 530)
				return true;
			if (pos.x >= 440)
				reset();
			else
				zoom = std::clamp(zoom * (pos.x < 380 ? .8f : 1.25f), .5f, 3.f);
			enlarged.reset();
		}
		else
		{
			last = pos;
			dragging = true;
		}
	}
	if (e->type() == EVENT_MOUSE_UP)
	{
		if (!dragging && pos.y >= 440 && pos.y < 478 && pos.x >= 530 && pos.x < 620)
			inspecting = false;
		dragging = false;
	}
	if (e->type() == EVENT_MOUSE_MOVE && dragging && pos != last)
	{
		yaw += (pos.x - last.x) * .75f;
		pitch = std::clamp(pitch + (pos.y - last.y) * .6f, -115.f, 85.f);
		last = pos;
		enlarged.reset();
	}
	if (e->type() == EVENT_MOUSE_SCROLL)
	{
		zoom = std::clamp(zoom * std::pow(1.15f, float(mouse.WheelVertical)), .5f, 3.f);
		enlarged.reset();
	}
	return true;
}

void ModelPreview::render(const Form &form)
{
	if (!available)
		return;
	const int scale = fw().uiGetScale();
	const auto origin = form.getLocationOnScreen();
	auto &r = *fw().renderer;
	auto button = [&](int x, int y, int w, const UString &label)
	{
		auto text = ui().getFont("smalfont")->getString(label);
		auto at = origin + Vec2<int>{x, y} * scale;
		auto size = Vec2<int>{w, 30} * scale;
		r.drawFilledRect(at, size, Colour{13, 43, 60});
		r.drawRect(at, size, Colour{118, 180, 202}, scale);
		auto extent = Vec2<int>(text->size) * scale;
		r.drawScaled(text, at + (size - extent) / 2, extent);
	};
	if (!inspecting)
	{
		button(426, 4, 78, tr("Inspect"));
		return;
	}
	if (!enlarged)
		enlarged = draw({640, 438}, false);
	if (!enlarged)
	{
		inspecting = dragging = false;
		return;
	}
	r.drawFilledRect(origin, Vec2<int>{640, 480} * scale, Colour{7, 24, 34});
	r.drawScaled(enlarged, origin, Vec2<int>(enlarged->size) * scale);
	auto hint = ui().getFont("smalfont")->getString(tr("Drag to rotate"));
	r.drawScaled(hint, origin + Vec2<int>{20, 452} * scale, Vec2<int>(hint->size) * scale);
	button(320, 444, 56, "-");
	button(380, 444, 56, "+");
	button(440, 444, 86, tr("Reset"));
	button(530, 444, 86, tr("Back"));
}
} // namespace OpenApoc
