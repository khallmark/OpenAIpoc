#include "game/ui/tileview/film.h"
#include "framework/filmsound.h"
#include "framework/framework.h"
#include "framework/image.h"
#include "framework/logger.h"
#include "framework/renderer.h"
#include "framework/sound_interface.h"
#include "framework/stage.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battleunit.h"
#include "game/state/battle/battleunitmission.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/agenttype.h"
#include "game/state/rules/city/citycommonsamplelist.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/rules/city/vequipmenttype.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/organisation.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_vehicle.h"
#include "game/ui/tileview/battletileview.h"
#include "game/ui/tileview/battleview.h"
#include "game/ui/tileview/citytileview.h"
#include <SDL_events.h>
#include <SDL_video.h>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <glm/geometric.hpp>
#include <iostream>
#include <map>
#include <sstream>
#include <thread>
#include <vector>

namespace OpenApoc
{
extern int filmTraffic;
namespace
{
constexpr double PI = 3.141592653589793;
struct Key
{
	double x, y, z, yaw, pitch, scale, hour, rate;
	int pass;
};
struct Shot
{
	int w = 3840, h = 2160, fps = 60, every = 1, warm = 0;
	std::string out, follow, subject, sounds;
	bool ui = false, fly = false; // fly: a perspective camera with its eye at the key
	std::string aim;              // which craft it looks at
	std::string classic;          // the same picture in the old graphics goes here
	int zoom = 2;
	double swing = 0; // how much of the followed craft's heading the camera turns with
	std::vector<Key> keys;
	std::multimap<int, std::string> events;
};
bool read(Shot &s)
{
	const char *path = std::getenv("OA_FILM");
	if (!path)
		return false;
	// The pictures go to a file. Keep the window off the desktop.
	static bool hidden = false;
	if (auto window = SDL_GL_GetCurrentWindow(); window && !hidden && !std::getenv("OA_SHOW"))
	{
		SDL_HideWindow(window);
		hidden = true;
	}
	std::ifstream in(path);
	if (!in)
		return false;
	std::string line, word;
	while (std::getline(in, line))
	{
		std::istringstream l(line);
		l >> word;
		if (word == "size")
			l >> s.w >> s.h;
		else if (word == "fps")
			l >> s.fps;
		else if (word == "every")
			l >> s.every;
		else if (word == "warm")
			l >> s.warm;
		else if (word == "ui")
			l >> s.ui;
		else if (word == "fly")
			l >> s.fly;
		else if (word == "aim")
			l >> s.aim;
		else if (word == "classic")
		{
			l >> s.zoom;
			std::getline(l >> std::ws, s.classic);
		}
		else if (word == "follow")
			l >> s.follow >> s.swing;
		else if (word == "subject")
			l >> s.subject;
		else if (word == "sounds")
			std::getline(l >> std::ws, s.sounds);
		else if (word == "out")
			std::getline(l >> std::ws, s.out);
		else if (word == "ev")
		{
			int f;
			std::string rest;
			l >> f;
			std::getline(l >> std::ws, rest);
			s.events.emplace(f, rest);
		}
		else if (word == "cam")
		{
			Key k{};
			l >> k.x >> k.y >> k.z >> k.yaw >> k.pitch >> k.scale >> k.hour >> k.rate >> k.pass;
			s.keys.push_back(k);
		}
	}
	return !s.keys.empty();
}
void done() { std::remove(std::getenv("OA_FILM")); }

std::map<std::string, sp<Vehicle>> cast;
std::map<std::string, std::pair<double, Vec3<float>>> spins; // degrees a second, and where it hangs
std::map<std::string, Vec3<float>> marks;                    // what they keep firing at
sp<Vehicle> star(const std::string &name)
{
	auto found = cast.find(name);
	return found == cast.end() ? nullptr : found->second;
}

void direct(GameState &state, const std::string &text)
{
	std::istringstream l(text);
	std::string what, name, other;
	l >> what;
	auto &city = *state.current_city;
	const auto ref = [&](const sp<Vehicle> &v)
	{ return StateRef<Vehicle>{&state, Vehicle::getId(state, v)}; };
	const auto nearest = [&](float x, float y)
	{
		StateRef<Building> best;
		float least = 1e9;
		for (const auto &b : city.buildings)
		{
			const float dx = (b->bounds.p0.x + b->bounds.p1.x) / 2.f - x,
			            dy = (b->bounds.p0.y + b->bounds.p1.y) / 2.f - y;
			if (dx * dx + dy * dy < least && b->isAlive())
			{
				least = dx * dx + dy * dy;
				best = b;
			}
		}
		return best;
	};
	if (what == "spawn" || what == "gateout")
	{
		std::string type, owner;
		float x = 0, y = 0, z = 0, facing = 0;
		int gate = 0;
		l >> name >> type >> owner;
		if (what == "spawn")
			l >> x >> y >> z >> facing;
		else
			l >> gate;
		const StateRef<Organisation> org = owner == "x"   ? state.getPlayer()
		                                   : owner == "a" ? state.getAliens()
		                                   : owner == "c"
		                                       ? state.getCivilian()
		                                       : StateRef<Organisation>{&state, "ORG_" + owner};
		StateRef<VehicleType> t{&state, "VEHICLETYPE_" + type};
		sp<Vehicle> v;
		if (what == "spawn")
			v = city.placeVehicle(state, t, org, Vec3<float>{x, y, z}, float(facing * PI / 180));
		else
		{
			v = city.placeVehicle(state, t, org);
			v->city = state.current_city;
			v->betweenDimensions = true;
			v->destinationPortalIndex = gate;
			v->leaveDimensionGate(state);
		}
		cast[name] = v;
		if (type.rfind("ALIEN_", 0) == 0) // a UFO that vanishes makes a poor subject
			for (auto it = v->equipment.begin(); it != v->equipment.end();)
				if ((*it)->type->cloaking)
					it = v->equipment.erase(it);
				else
					++it;
		std::string item;
		while (l >> item)
			if (item == "bare")
			{
				for (auto it = v->equipment.begin(); it != v->equipment.end();)
					if ((*it)->type->type == EquipmentSlotType::VehicleWeapon)
						it = v->equipment.erase(it);
					else
						++it;
			}
			else if (item == "shield")
				v->shield = v->getMaxShield();
			else if (item == "loaded")
			{
				for (auto &e : v->equipment)
					e->ammo = 5000;
			}
			else if (!v->addEquipment(state,
			                          StateRef<VEquipmentType>{&state, "VEQUIPMENTTYPE_" + item}))
				std::cerr << "film: no room for " << item << " in " << name << '\n';
		return;
	}
	if (what == "battle" || what == "ufo")
	{
		// battle X Y SOLDIERS ARMOUR TECH CIVILIANS alien=count... fights in the building there.
		float x = 0, y = 0;
		std::string craft;
		int soldiers, armour, tech, civilians;
		if (what == "battle")
			l >> x >> y;
		else
			l >> craft;
		l >> soldiers >> armour >> tech >> civilians;
		std::map<StateRef<AgentType>, int> aliens;
		std::string kind;
		int number;
		while (l >> kind >> number)
			aliens[{&state, "AGENTTYPE_" + kind}] = number;
		StateRef<Building> place = nearest(x, y);
		const std::vector<std::vector<std::string>> sets{
		    {"MEGAPOL_HELMET", "MEGAPOL_BODY_ARMOR", "MEGAPOL_LEFT_ARM_ARMOR",
		     "MEGAPOL_RIGHT_ARM_ARMOR", "MEGAPOL_LEG_ARMOR"},
		    {"MARSEC_HEAD_UNIT", "MARSEC_BODY_UNIT", "MARSEC_LEFT_ARM_UNIT",
		     "MARSEC_RIGHT_ARM_UNIT", "MARSEC_LEG_UNITS"},
		    {"X-COM_HEAD_SHIELD", "X-COM_BODY_SHIELD", "X-COM_LEFT_ARM_SHIELD",
		     "X-COM_RIGHT_ARM_SHIELD", "X-COM_LEG_SHIELDS"}};
		std::list<StateRef<Agent>> agents;
		auto base = state.current_base;
		for (int i = 0; i < soldiers; i++)
		{
			const char *kinds[] = {"HUMAN", "HYBRID", "HUMAN", "ANDROID"};
			auto agent = state.agent_generator.createAgent(
			    state, state.getPlayer(),
			    StateRef<AgentType>{&state, std::string("AGENTTYPE_X-COM_AGENT_") + kinds[i % 4]});
			std::list<const AEquipmentType *> kit =
			    EquipmentSet::getForType(state, EquipmentSet::Type::Human, tech)
			        ->generateEquipmentList(state);
			for (const auto &item : sets[(armour == 3 ? i : armour) % 3])
				kit.push_back(state.agent_equipment["AEQUIPMENTTYPE_" + item].get());
			for (auto &t : kit)
				if (t)
					agent->addEquipmentByType(state, {&state, t->id}, true);
			agent->city = state.current_city;
			agent->homeBuilding = base->building;
			agent->enterBuilding(state, what == "battle" ? place : base->building);
			agents.push_back(agent);
		}
		if (what == "battle")
		{
			std::cerr << "film: battle in " << place->name << '\n';
			Battle::beginBattle(state, false, state.getAliens(), agents, &aliens, nullptr,
			                    &civilians, StateRef<Vehicle>{}, place);
		}
		else
		{
			auto ufo =
			    city.placeVehicle(state, {&state, "VEHICLETYPE_" + craft}, state.getAliens());
			auto ours = city.placeVehicle(state, {&state, "VEHICLETYPE_VALKYRIE_INTERCEPTOR"},
			                              state.getPlayer());
			Battle::beginBattle(state, false, state.getAliens(), agents, &aliens, ref(ours),
			                    ref(ufo));
		}
		Battle::enterBattle(state);
		fw().stageQueueCommand(
		    {StageCmd::Command::REPLACEALL, mksp<BattleView>(state.shared_from_this())});
		return;
	}
	if (what == "dimension")
	{
		l >> name;
		state.current_city = {&state, name};
		return;
	}
	if (what == "who")
	{
		for (auto &[id, v] : state.vehicles)
			if (v->tileObject && v->city == state.current_city)
				std::cerr << "film: who " << v->type.id.substr(12) << ' '
				          << int((v->position.x - 20) * 32) << ' ' << int((v->position.y - 20) * 32)
				          << ' ' << int((v->position.z - 1) * 16) << ' '
				          << int(v->facing * 180 / PI) << ' ' << glm::length(v->velocity) << '\n';
		return;
	}
	if (what == "car" || what == "adopt")
	{
		std::string type;
		float x0, y0, x1 = 0, y1 = 0;
		l >> name >> type >> x0 >> y0;
		const StateRef<VehicleType> t{&state, type == "any" ? "VEHICLETYPE_CIVILIAN_CAR"
		                                                    : "VEHICLETYPE_" + type};
		if (what == "adopt")
		{
			float least = 1e9;
			for (auto &[id, v] : state.vehicles)
				if (v->tileObject && v->city == state.current_city &&
				    (type == "any" ? v->type->isGround() : v->type == t) &&
				    glm::length(v->velocity) > 0)
				{
					const float dx = v->position.x - x0, dy = v->position.y - y0;
					if (dx * dx + dy * dy < least)
					{
						least = dx * dx + dy * dy;
						cast[name] = v;
					}
				}
			if (auto v = star(name))
				std::cerr << "film: adopted " << v->type.id << " at " << v->position.x << ' '
				          << v->position.y << ' ' << v->position.z << '\n';
			return;
		}
		l >> x1 >> y1;
		auto from = nearest(x0, y0), to = nearest(x1, y1);
		auto v = city.placeVehicle(state, t, from->owner, from);
		v->setMission(state, VehicleMission::gotoBuilding(state, *v, to, false));
		cast[name] = v;
		std::cerr << "film: car from " << from->name << " to " << to->name << '\n';
		return;
	}
	if (what == "traffic")
	{
		l >> filmTraffic;
		const int sent = city.dispatchAmbientTraffic(state);
		std::cerr << "film: traffic " << sent << '\n';
		filmTraffic = 0;
		return;
	}
	if (what == "gate")
	{
		int i;
		float x, y, z;
		l >> i >> x >> y >> z;
		if (i < int(city.portals.size()))
			city.portals[i]->setPosition({x, y, z});
		return;
	}
	if (what == "gates")
	{
		for (auto &p : city.portals)
			std::cerr << "film: gate " << p->position.x << ' ' << p->position.y << ' '
			          << p->position.z << '\n';
		return;
	}
	if (what == "tower")
	{
		float x, y;
		l >> x >> y;
		if (auto b = nearest(x, y))
		{
			std::cerr << "film: collapse " << b->name << '\n';
			b->collapse(state);
		}
		return;
	}
	if (what == "blast")
	{
		float x, y, z;
		l >> name >> x >> y >> z;
		city.placeDoodad(StateRef<DoodadType>{&state, name}, {x, y, z});
		return;
	}
	if (what == "clear")
	{
		for (auto &[n, v] : cast)
			if (v->tileObject)
				v->removeFromMap(state);
		for (auto &[n, v] : cast)
			v->die(state, true);
		cast.clear();
		spins.clear();
		marks.clear();
		return;
	}
	if (what == "ruin")
	{
		// ruin POWER X0 Y0 Z0 X1 Y1 Z1: a blast on the way from one place to the next, in texels
		int power;
		Vec3<float> from, to, at;
		l >> power >> from.x >> from.y >> from.z >> to.x >> to.y >> to.z;
		const auto tiles = [](Vec3<float> p)
		{ return Vec3<float>{p.x / 32 + 20, p.y / 32 + 20, p.z / 16 + 1}; };
		const auto struck =
		    city.outside ? city.outside(tiles(from), tiles(to), power, at) : City::Struck::Nothing;
		if (struck == City::Struck::Nothing || struck == City::Struck::Ground)
		{
			std::cerr << "film: no ruin on " << text << '\n';
			return;
		}
		city.ruinHits.push_back({at, power});
		city.placeDoodad({&state, struck == City::Struck::Collapse ? "DOODAD_5_SMOKE_EXPLOSION"
		                                                           : "DOODAD_3_EXPLOSION"},
		                 at);
		fw().soundBackend->playSample(state.city_common_sample_list->sceneryExplosion, at);
		return;
	}
	if (what == "clearsky")
	{
		// Everything that flies but what the script brought.
		for (auto &[id, v] : state.vehicles)
			if (v->tileObject && v->owner == state.getAliens() && v->city == state.current_city)
				v->removeFromMap(state);
		return;
	}
	if (what == "buildings")
	{
		for (const auto &b : city.buildings)
			std::cerr << "film: building " << b->bounds.p0.x << ' ' << b->bounds.p0.y << ' '
			          << b->bounds.p1.x << ' ' << b->bounds.p1.y << ' ' << b->name << " | "
			          << b->function.id << '\n';
		return;
	}
	l >> name;
	auto v = star(name);
	if (!v)
	{
		std::cerr << "film: nobody called " << name << " for " << what << '\n';
		return;
	}
	if (what == "fireat")
	{
		// fireat NAME X Y Z: keep shooting there, in texels
		Vec3<float> p;
		if (l >> p.x >> p.y >> p.z)
			marks[name] = {p.x / 32 + 20, p.y / 32 + 20, p.z / 16 + 1};
		else
			marks.erase(name);
	}
	else if (what == "go")
	{
		int x, y, z;
		l >> x >> y >> z;
		v->setMission(state, VehicleMission::gotoLocation(state, *v, {x, y, z}));
	}
	else if (what == "then")
	{
		int x, y, z;
		l >> x >> y >> z;
		v->addMission(state, VehicleMission::gotoLocation(state, *v, {x, y, z}), true);
	}
	else if (what == "patrol")
		v->setMission(state, VehicleMission::patrol(state, *v));
	else if (what == "attack")
	{
		l >> other;
		if (auto t = star(other))
			v->setMission(state, VehicleMission::attackVehicle(state, *v, ref(t)));
	}
	else if (what == "escort")
	{
		l >> other;
		if (auto t = star(other))
			v->setMission(state, VehicleMission::followVehicle(state, *v, ref(t)));
	}
	else if (what == "bomb")
	{
		float x, y;
		l >> x >> y;
		if (auto b = nearest(x, y))
			v->setMission(state, VehicleMission::attackBuilding(state, *v, b));
	}
	else if (what == "spin")
	{
		l >> spins[name].first;
		spins[name].second = v->position;
	}
	else if (what == "face")
	{
		double facing;
		l >> facing;
		v->facing = v->goalFacing = float(facing * PI / 180);
	}
	else if (what == "stop")
		v->missions.clear();
	else if (what == "leave")
		v->setMission(state, VehicleMission::gotoPortal(state, *v));
	else if (what == "health")
		l >> v->health;
	else if (what == "high")
		v->altitude = Vehicle::Altitude::Highest;
	else if (what == "low")
		v->altitude = Vehicle::Altitude::Low;
	else if (what == "down")
	{
		v->health =
		    std::max(1, v->type->crash_health > 0 ? v->type->crash_health : v->getMaxHealth() / 4);
		if (v->type->type == VehicleType::Type::UFO)
			v->crash(state, nullptr);
		else
			v->startFalling(state);
	}
	else
		std::cerr << "film: what is " << what << "?\n";
}

// Notes when the game plays which sound, for the film's own mix.
struct Ear
{
	std::ofstream list;
	int frame = 0;
	std::map<const Sample *, std::string> known;
	explicit Ear(const std::string &path)
	{
		if (path.empty())
			return;
		list.open(path);
		Film::heard = [this](const sp<Sample> &sample, float gain) { hear(*sample, gain); };
	}
	~Ear() { Film::heard = nullptr; }
	void hear(const Sample &sample, float gain)
	{
		if (frame < 0)
			return;
		auto [found, fresh] = known.emplace(&sample, "");
		if (fresh)
		{
			for (char c : sample.path)
				found->second += std::isalnum(c) ? c : '_';
			const auto &f = sample.format;
			const uint32_t bytes = sample.sampleCount * f.getSampleSize() * f.channels;
			std::ofstream out(std::string(std::getenv("OA_SOUNDS")) + "/" + found->second + ".wav",
			                  std::ios::binary);
			const auto put = [&](uint32_t v, int n)
			{ out.write(reinterpret_cast<const char *>(&v), n); };
			out << "RIFF";
			put(36 + bytes, 4);
			out << "WAVEfmt ";
			put(16, 4);
			put(1, 2);
			put(f.channels, 2);
			put(f.frequency, 4);
			put(f.frequency * f.channels * f.getSampleSize(), 4);
			put(f.channels * f.getSampleSize(), 2);
			put(f.getSampleSize() * 8, 2);
			out << "data";
			put(bytes, 4);
			out.write(reinterpret_cast<const char *>(sample.data.get()), bytes);
		}
		list << frame << ' ' << gain << ' ' << found->second << std::endl;
	}
};

struct Pipe
{
	FILE *file;
	bool open = false;
	explicit Pipe(const std::string &command) : file(popen(command.c_str(), "w")) {}
	~Pipe()
	{
		if (file)
			pclose(file);
	}
	void operator()(const uint8_t *data, int w, int h)
	{
		SDL_PumpEvents(); // or macOS calls the game unresponsive
		if (file && open)
			fwrite(data, 4, size_t(w) * h, file);
	}
};
// Reads a page back and enlarges it without smoothing.
void enlarge(Pipe &pipe, const sp<Surface> &page, int zoom, int w, int h)
{
	auto shown = std::dynamic_pointer_cast<RGBImage>(page->rendererPrivateData->readBack());
	if (!shown)
		return;
	RGBImageLock lock(shown, ImageLockUse::Read);
	const auto *from = static_cast<const uint32_t *>(lock.getData());
	static std::vector<uint32_t> big;
	big.resize(size_t(w) * h);
	for (int y = 0; y < h; y++)
		for (int x = 0; x < w; x++)
			big[size_t(y) * w + x] = from[size_t(y / zoom) * shown->size.x + x / zoom];
	pipe(reinterpret_cast<const uint8_t *>(big.data()), w, h);
}
} // namespace

bool CityTileView::film()
{
	Shot shot;
	if (Film::on || !tilePlugin || !read(shot))
		return false;
	Film::on = true;
	Film::dt = 1.f / shot.fps;
	std::cerr << "film: " << shot.keys.size() << " frames\n";
	const auto home = state.current_city;
	Ear ear(shot.sounds);
	ear.frame = -1;
	double due = 0;
	uint64_t made = 0;
	const auto step = [&]
	{
		for (auto &[id, v] : state.vehicles)
		{
			v->stepStartPosition = v->position;
			v->hasStepStart = true;
		}
		for (auto &[name, at] : marks)
			if (auto v = star(name); v && v->tileObject)
				v->setManualFirePosition(at);
		state.update(1);
		++made;
	};
	if (tilePlugin && state.current_city.id == "CITYMAP_HUMAN")
		state.current_city->outside =
		    [this](Vec3<float> from, Vec3<float> to, int power, Vec3<float> &at)
		{ return tilePlugin->strike(from, to, power, at); };
	const auto play = [&](int from, int to)
	{
		for (auto e = shot.events.lower_bound(from); e != shot.events.end() && e->first < to; ++e)
			direct(state, e->second);
	};
	// What the script sets up before the first frame.
	play(-1000000, 0);
	for (int i = 0; i < shot.warm; i++)
	{
		step();
		if (i % 100 == 0)
			SDL_PumpEvents();
	}
	made = 0;
	auto &r = *fw().renderer;
	sp<Surface> page;
	bool steady = false;
	const auto draw = [&](const Key &k)
	{
		if (shot.ui)
		{
			// The game's own screen: the city, its interface and all.
			Film::hour = k.hour;
			orbit.yaw = k.yaw;
			orbit.pitch = k.pitch;
			orbit.scale = k.scale;
			want3d = k.pass != 9;
			centerPos = {float(k.x / 32 + 20), float(k.y / 32 + 20), float(k.z / 16 + 1)};
			auto keep = std::move(Film::sink);
			Film::sink = nullptr;
			if (!page)
				page = mksp<Surface>(Vec2<unsigned>{unsigned(fw().displayGetWidth()),
				                                    unsigned(fw().displayGetHeight())});
			{
				RendererSurfaceBinding b(r, page);
				render();
			}
			r.flush();
			auto shown = std::dynamic_pointer_cast<RGBImage>(page->rendererPrivateData->readBack());
			Film::sink = std::move(keep);
			if (!shown)
				return false;
			RGBImageLock lock(shown, ImageLockUse::Read);
			Film::sink(static_cast<const uint8_t *>(lock.getData()), shown->size.x, shown->size.y);
			return k.pass == 9 || scene3d;
		}
		CityCamera camera;
		camera.yaw = k.yaw;
		camera.pitch = k.pitch;
		camera.scale = k.scale;
		camera.center = {k.x, k.y, k.z};
		if (auto v = star(shot.follow))
		{
			static Vec3<double> last;
			if (v->tileObject)
				last = (Vec3<double>(v->tileObject->getDrawCenter()) - Vec3<double>{20, 20, 1}) *
				       Vec3<double>{32, 32, 16};
			if (shot.fly)
			{
				// Its key is right of, ahead of and above the craft, and turns with it.
				static double heading = 0;
				double wanted = v->facing;
				// Two: always on the line from what it looks at.
				if (auto t = star(shot.aim); shot.swing == 2 && t && t->tileObject && t != v)
				{
					const auto d = t->tileObject->getDrawCenter() - v->tileObject->getDrawCenter();
					wanted = std::atan2(d.x, -d.y);
				}
				if (!steady)
					heading = wanted;
				heading += std::remainder(wanted - heading, 2 * PI) * .07;
				steady = true;
				const double h = heading * std::min(shot.swing, 1.);
				camera.center = last + Vec3<double>{std::cos(h) * k.x + std::sin(h) * k.y,
				                                    std::sin(h) * k.x - std::cos(h) * k.y, k.z};
				camera.yaw = 90 + h * 180 / PI + k.yaw;
			}
			else
			{
				camera.center += last;
				if (shot.swing != 0)
					camera.yaw += shot.swing * v->facing * 180 / PI;
			}
		}
		if (auto t = star(shot.aim); t && shot.fly)
		{
			static Vec3<double> seen;
			if (t->tileObject)
				seen = (Vec3<double>(t->tileObject->getDrawCenter()) - Vec3<double>{20, 20, 1}) *
				       Vec3<double>{32, 32, 16};
			const auto d = seen - camera.center;
			camera.yaw = std::atan2(-d.y, -d.x) * 180 / PI + k.yaw;
			camera.pitch =
			    std::atan2(-d.z * std::sqrt(2. / 3), std::hypot(d.x, d.y)) * 180 / PI + k.pitch;
		}
		fw().soundBackend->setListenerPosition(
		    Vec3<float>(camera.center / Vec3<double>{32, 32, 16}) + Vec3<float>{20, 20, 1});
		Film::hour = k.hour;
		setenv("OA_PASS", std::to_string(k.pass).c_str(), 1);
		Vec3<float> place;
		auto seen = star(shot.subject);
		if (seen && seen->tileObject)
			place = seen->tileObject->getDrawCenter();
		return tilePlugin->scene(r, state, {shot.w, shot.h}, camera, *day_palette,
		                         {true, OA_CLEAR, *day_palette, *twilight_palette,
		                          seen && seen->tileObject ? &place : nullptr},
		                         sceneCount);
	};
	setenv("OA_FLY", shot.fly ? "1" : "0", 1);
	Film::sink = [](const uint8_t *, int, int) {};
	// The city is built in the background. Wait for it.
	state.current_city->map->stepFraction = 1;
	bool ready = false;
	for (int i = 0; i < 600 && !ready; i++)
	{
		ready = draw(shot.keys.front());
		if (!ready)
		{
			SDL_PumpEvents();
			std::this_thread::sleep_for(std::chrono::milliseconds(100));
		}
	}
	// A city changed by the last shot is rebuilt a second after it settles.
	for (int i = 0; i < 15 && ready; i++)
	{
		draw(shot.keys.front());
		SDL_PumpEvents();
		std::this_thread::sleep_for(std::chrono::milliseconds(100));
	}
	if (ready)
	{
		Pipe pipe(shot.out);
		pipe.open = true;
		Film::sink = std::ref(pipe);
		Pipe before(shot.classic.empty() ? "true" : shot.classic);
		before.open = !shot.classic.empty();
		sp<Surface> small;
		const auto drawClassic = [&](const Key &k)
		{
			const auto size = dpySize;
			const auto colours = pal;
			dpySize = {shot.w / shot.zoom, shot.h / shot.zoom};
			pal = day_palette;
			want3d = scene3d = false;
			centerPos = {float(k.x / 32 + 20), float(k.y / 32 + 20), float(k.z / 16 + 1)};
			if (!small)
				small = mksp<Surface>(Vec2<unsigned>(dpySize));
			{
				RendererSurfaceBinding b(r, small);
				CityTileView::render();
			}
			r.flush();
			enlarge(before, small, shot.zoom, shot.w, shot.h);
			want3d = true;
			pal = colours;
			dpySize = size;
		};
		for (int i = 0; i < int(shot.keys.size()); i++)
		{
			ear.frame = i;
			play(i, i + 1);
			due += shot.keys[i].rate / shot.fps;
			while (double(made) < due)
				step();
			for (auto &[name, spin] : spins)
				if (auto v = star(name); v && v->tileObject)
				{
					v->facing = v->goalFacing = float(
					    std::fmod(v->facing + spin.first * PI / 180 / shot.fps + 2 * PI, 2 * PI));
					v->velocity = {0, 0, 0};
					v->setPosition(spin.second);
					v->stepStartPosition = v->position;
				}
			state.current_city->map->stepFraction = made ? float(1 - (double(made) - due)) : 1.f;
			if (i % shot.every == 0 && !draw(shot.keys[i]))
			{
				std::cerr << "film: lost the picture at " << i << '\n';
				break;
			}
			if (before.open && i % shot.every == 0)
				drawClassic(shot.keys[i]);
		}
	}
	else
		std::cerr << "film: no 3D view\n";
	state.current_city = home;
	Film::sink = nullptr;
	Film::hour = -1;
	Film::on = false;
	setenv("OA_PASS", "0", 1);
	setenv("OA_FLY", "0", 1);
	done();
	std::cerr << "film: done\n";
	return true;
}

namespace
{
// Sets what a turntable's figure wears, holds and does.
void tune(Film::Pose &p, const std::vector<std::string> &words, unsigned &face)
{
	static const std::map<std::string, std::vector<std::string>> suits{
	    {"megapol",
	     {"MEGAPOL_BODY_ARMOR", "MEGAPOL_HELMET", "MEGAPOL_LEFT_ARM_ARMOR",
	      "MEGAPOL_RIGHT_ARM_ARMOR", "MEGAPOL_LEG_ARMOR"}},
	    {"marsec",
	     {"MARSEC_BODY_UNIT", "MARSEC_HEAD_UNIT", "MARSEC_LEFT_ARM_UNIT", "MARSEC_RIGHT_ARM_UNIT",
	      "MARSEC_LEG_UNITS"}},
	    {"xcom",
	     {"X-COM_BODY_SHIELD", "X-COM_HEAD_SHIELD", "X-COM_LEFT_ARM_SHIELD",
	      "X-COM_RIGHT_ARM_SHIELD", "X-COM_LEG_SHIELDS"}}};
	static const char *slots[] = {"body", "helmet", "left", "right", "legs"};
	for (const auto &word : words)
	{
		const auto at = word.find('=');
		const std::string key = word.substr(0, at),
		                  value = at == std::string::npos ? "" : word.substr(at + 1);
		const float number = float(std::atof(value.c_str()));
		if (key == "suit")
		{
			auto suit = suits.find(value);
			for (int i = 0; i < 5; i++)
				p.armour[i] = suit == suits.end() ? "" : "AEQUIPMENTTYPE_" + suit->second[i];
		}
		for (int i = 0; i < 5; i++)
			if (key == slots[i])
			{
				auto suit = suits.find(value);
				p.armour[i] = suit == suits.end() ? "" : "AEQUIPMENTTYPE_" + suit->second[i];
			}
		if (key == "item")
			p.item = value.empty() ? "" : "AEQUIPMENTTYPE_" + value;
		else if (key == "face")
			face = unsigned(number);
		else if (key == "x")
			p.x = number;
		else if (key == "y")
			p.y = number;
		else if (key == "up")
			p.z = Film::stage.z + number;
		else if (key == "facing")
			p.facing = float(number * PI / 180);
		else if (key == "spin")
			p.spin = float(number * PI / 180);
		else if (key == "pace")
			p.pace = number;
		else if (key == "aim")
			p.aim = float(number * PI / 180);
		else if (key == "pose")
			p.body = int(number);
		else if (key == "hand")
			p.hand = int(number);
		else if (key == "done")
			p.handDone = number;
		else if (key == "gait")
			p.gait = int(number);
		else if (key == "cloak")
			p.cloaked = int(number);
	}
}
} // namespace

bool BattleTileView::film()
{
	Shot shot;
	if (Film::on || !battlePlugin || !read(shot))
		return false;
	Film::on = true;
	auto &state = this->state;
	auto &battle = *state.current_battle;
	std::cerr << "film: battle " << battle.size.x << 'x' << battle.size.y << 'x' << battle.size.z
	          << ", " << shot.keys.size() << " frames\n";
	Ear ear(shot.sounds);
	ear.frame = -1;
	std::map<std::string, sp<BattleUnit>> units;
	int top = battle.size.z;
	bool walls = true;
	const auto direct = [&](const std::string &text)
	{
		std::istringstream l(text);
		std::string what, name, type, other;
		float x = 0, y = 0, z = 0;
		l >> what;
		if (what == "units")
		{
			for (const auto &[id, u] : battle.units)
				std::cerr << "film: unit " << id << ' ' << u->owner.id << ' ' << u->agent->type.id
				          << ' ' << u->position.x << ' ' << u->position.y << ' ' << u->position.z
				          << (u->isConscious() ? "" : " down") << '\n';
		}
		else if (what == "top")
		{
			l >> top;
			if (!top && units.count("a0")) // the floor the fight is on
				top = int(units["a0"]->position.z) + 1;
		}
		else if (what == "walls")
			l >> walls;
		else if (what == "stage")
		{
			auto &s = Film::stage;
			s = {};
			s.on = bool(l >> s.x >> s.y >> s.z >> s.radius);
			int tint = -1;
			l >> tint;
			if (s.on && tint >= 0)
				setenv("OA_STAGE", std::to_string(tint).c_str(), 1);
			else
				unsetenv("OA_STAGE");
		}
		else if (what == "pose" || what == "thing")
		{
			// pose NAME AGENTTYPE X Y key=value..., thing NAME ITEM X Y key=value...
			auto &p = Film::stage.poses[(l >> name, name)];
			p = {};
			p.thing = what == "thing";
			l >> p.type >> p.x >> p.y;
			p.type = (p.thing ? "AEQUIPMENTTYPE_" : "AGENTTYPE_") + p.type;
			p.z = Film::stage.z;
			unsigned face = 0;
			std::string word;
			std::vector<std::string> words;
			while (l >> word)
				words.push_back(word);
			tune(p, words, face);
			if (p.thing)
				return;
			StateRef<AgentType> kind{&state, p.type};
			p.large = kind->bodyType->large;
			if (!kind->image_packs.empty())
				for (auto part : {BodyPart::Body, BodyPart::Helmet})
				{
					auto &pack = kind->image_packs[face % kind->image_packs.size()];
					if (auto found = pack.find(part); found != pack.end())
						p.look += found->second.id + " ";
				}
		}
		else if (what == "tune")
		{
			auto &p = Film::stage.poses[(l >> name, name)];
			unsigned face = 0;
			std::string word;
			std::vector<std::string> words;
			while (l >> word)
				words.push_back(word);
			tune(p, words, face);
		}
		else if (what == "arm" || what == "wear" || what == "kit" || what == "throw")
		{
			l >> name >> type;
			auto found = units.find(name);
			if (found == units.end())
			{
				std::cerr << "film: no unit " << name << " to " << what << '\n';
				return;
			}
			auto &u = *found->second;
			auto &agent = *u.agent;
			const auto empty = [&](EquipmentSlotType slot)
			{
				while (auto held = agent.getFirstItemInSlot(slot, false))
					agent.removeEquipment(state, held);
			};
			if (what == "wear")
			{
				static const std::array<EquipmentSlotType, 5> slots{
				    EquipmentSlotType::ArmorBody, EquipmentSlotType::ArmorHelmet,
				    EquipmentSlotType::ArmorLeftHand, EquipmentSlotType::ArmorRightHand,
				    EquipmentSlotType::ArmorLegs};
				Film::Pose p;
				unsigned face = 0;
				tune(p, {"suit=" + type}, face);
				for (auto slot : slots)
					empty(slot);
				for (const auto &item : p.armour)
					if (!item.empty())
						agent.addEquipmentByType(state, {&state, item}, true);
				return;
			}
			const StateRef<AEquipmentType> kind{&state, "AEQUIPMENTTYPE_" + type};
			state.agent_equipment[kind.id]->research_dependency = {}; // the film knows them all
			if (what != "kit")
			{
				empty(EquipmentSlotType::RightHand);
				empty(EquipmentSlotType::LeftHand);
			}
			auto item = agent.addEquipmentByType(
			    state, kind,
			    what == "kit" ? EquipmentSlotType::LeftHand : EquipmentSlotType::RightHand, true);
			if (!item)
			{
				std::cerr << "film: no hand for " << type << '\n';
				return;
			}
			if (what == "throw")
			{
				l >> other;
				auto at = units.find(other);
				if (at == units.end())
					return;
				item->prime(true);
				agent.modified_stats.strength = 100;
				if (!u.setMission(state, BattleUnitMission::throwItem(
				                             u, item, Vec3<int>(at->second->position))))
					std::cerr << "film: cannot throw " << type << '\n';
				return;
			}
			if (what == "arm")
			{
				if (!(l >> other) && !kind->ammo_types.empty())
					other = kind->ammo_types.begin()->id.substr(15);
				if (!other.empty())
				{
					item->payloadType = {&state, "AEQUIPMENTTYPE_" + other};
					item->ammo = 5000;
				}
				else
					item->ammo = std::max(item->ammo, 5000);
			}
			u.agent->updateModifiedStats();
		}
		else if (what == "strike")
			Film::stage.poses.erase((l >> name, name));
		else if (what == "spawn")
		{
			std::string owner;
			int fx, fy;
			l >> name >> type >> owner >> x >> y >> z >> fx >> fy;
			units[name] = battle.spawnUnit(state,
			                               owner == "x"   ? state.getPlayer()
			                               : owner == "a" ? state.getAliens()
			                                              : state.getCivilian(),
			                               {&state, "AGENTTYPE_" + type}, {x, y, z}, {fx, fy});
		}
		else if (what == "cast")
		{
			// cast NAME xcom|alien N: the Nth of that side
			int n;
			l >> name >> type >> n;
			for (const auto &[id, u] : battle.units)
				if (u->isConscious() &&
				    (type == "alien"  ? u->owner == state.getAliens()
				     : type == "xcom" ? u->owner == state.getPlayer()
				                      : u->owner == state.getCivilian()) &&
				    n-- == 0)
				{
					units[name] = u;
					std::cerr << "film: cast " << name << " = " << id << ' ' << u->agent->type.id
					          << ' ' << u->position.x << ' ' << u->position.y << ' '
					          << u->position.z << '\n';
				}
		}
		else if (what == "arena")
		{
			// arena NAME K REACH: stand NAME at the near end of the Kth most open strip of floor
			int k = 0, reach = 6;
			l >> name >> k >> reach;
			auto u = units.find(name);
			if (u == units.end())
				return;
			const auto size = battle.size;
			std::vector<std::vector<int>> bad(size.z, std::vector<int>(size.x * size.y, 1));
			for (int cz = 0; cz < size.z; cz++)
				for (int cy = 0; cy < size.y; cy++)
					for (int cx = 0; cx < size.x; cx++)
					{
						auto *tile = battle.map->getTile(cx, cy, cz);
						int cost = tile->getPassable(false, 24) && tile->getCanStand() ? 0 : 3;
						for (const auto &o : tile->ownedObjects)
							if (o->getType() == TileObject::Type::LeftWall ||
							    o->getType() == TileObject::Type::RightWall)
								cost += 4;
							else if (o->getType() == TileObject::Type::Feature)
								cost += 1;
						bad[cz][cy * size.x + cx] = cost;
					}
			std::vector<std::pair<int, Vec3<int>>> found;
			for (int cz = 0; cz < size.z; cz++)
				for (int cy = 5; cy < size.y - 5; cy++)
					for (int cx = 5; cx < size.x - reach - 5; cx++)
					{
						int cost = 0;
						for (int dy = -3; dy <= 3; dy++)
							for (int dx = -2; dx <= reach + 2; dx++)
								cost += bad[cz][(cy + dy) * size.x + cx + dx] *
								        (std::abs(dy) < 3 ? 2 : 1);
						found.push_back({cost, {cx, cy, cz}});
					}
			std::stable_sort(found.begin(), found.end(),
			                 [](const auto &a, const auto &b) { return a.first < b.first; });
			std::vector<Vec3<int>> kept;
			for (const auto &[cost, at] : found)
			{
				if (std::any_of(kept.begin(), kept.end(),
				                [&, at = at](const auto &q)
				                {
					                return q.z == at.z && std::abs(q.x - at.x) < reach + 2 &&
					                       std::abs(q.y - at.y) < 6;
				                }))
					continue;
				kept.push_back(at);
				if (int(kept.size()) <= k)
					continue;
				std::cerr << "film: arena " << k << " at " << at.x << ' ' << at.y << ' ' << at.z
				          << " cost " << cost << '\n';
				for (const auto &[id, other] : battle.units) // clear the floor
					if (other != u->second && other->tileObject && int(other->position.z) == at.z &&
					    std::abs(other->position.x - at.x - reach / 2) < reach / 2 + 4 &&
					    std::abs(other->position.y - at.y) < 5)
					{
						const Vec3<int> away{(at.x + size.x / 2) % size.x,
						                     (at.y + size.y / 2) % size.y, 0};
						for (int t = 0; t < 400; t++)
						{
							const Vec3<int> spot{(away.x + t % 20) % size.x,
							                     (away.y + t / 20) % size.y, at.z};
							auto *tile = battle.map->getTile(spot);
							if (!tile->getPassable(other->isLarge(), 32) || !tile->getCanStand() ||
							    tile->getUnitIfPresent(true))
								continue;
							other->setPosition(
							    state, {spot.x + .5f, spot.y + .5f, tile->getRestingPosition().z},
							    true);
							other->goalPosition = other->position;
							break;
						}
					}
				auto *tile = battle.map->getTile(at);
				u->second->missions.clear();
				u->second->setPosition(
				    state, {at.x + .5f, at.y + .5f, tile->getRestingPosition().z}, true);
				u->second->goalPosition = u->second->position;
				u->second->resetGoal();
				return;
			}
		}
		else if (what == "clean")
		{
			// smoke, fire and gas left by the shot before
			const auto old = battle.hazards;
			for (const auto &h : old)
				h->dieAndRemove(state, false);
		}
		else if (what == "near")
		{
			// near NAME OTHER DX DY: put one beside another, on the closest free floor
			l >> name >> type >> x >> y;
			auto u = units.find(name), o = units.find(type);
			if (u == units.end() || o == units.end())
				return;
			const auto want = Vec3<int>(o->second->position) + Vec3<int>{int(x), int(y), 0};
			for (int ring = 0; ring < 5; ring++)
				for (int dy = -ring; dy <= ring; dy++)
					for (int dx = -ring; dx <= ring; dx++)
					{
						const Vec3<int> at = want + Vec3<int>{dx, dy, 0};
						if (std::max(std::abs(dx), std::abs(dy)) != ring ||
						    !battle.map->tileIsValid(at))
							continue;
						auto *tile = battle.map->getTile(at);
						if (!tile->getPassable(false,
						                       u->second->agent->type->bodyType->maxHeight) ||
						    !tile->getCanStand() || tile->getUnitIfPresent(true))
							continue;
						u->second->missions.clear();
						u->second->setPosition(
						    state,
						    {at.x + .5f, at.y + .5f, at.z + tile->getRestingPosition().z - at.z},
						    true);
						u->second->goalPosition = u->second->position;
						u->second->resetGoal();
						return;
					}
			std::cerr << "film: no floor for " << name << '\n';
		}
		else if (what == "blast")
		{
			int power;
			std::string damage;
			l >> name >> damage >> x >> y >> z >> power;
			battle.addExplosion(state, Vec3<int>{int(x), int(y), int(z)}, {&state, name},
			                    {&state, "DAMAGETYPE_" + damage}, power, 10, state.getAliens());
		}
		else if (what == "hazard")
		{
			int ttl, power;
			std::string damage;
			l >> damage >> x >> y >> z >> ttl >> power;
			battle.placeHazard(state, state.getAliens(), nullptr, {&state, "DAMAGETYPE_" + damage},
			                   {int(x), int(y), int(z)}, ttl, power, 1, false);
		}
		else if (what == "go" || what == "run" || what == "rush" || what == "health" ||
		         what == "move" || what == "attack" || what == "hold")
		{
			l >> name;
			sp<BattleUnit> u;
			if (auto found = units.find(name); found != units.end())
				u = found->second;
			else if (auto known = battle.units.find(name); known != battle.units.end())
				u = known->second;
			if (!u)
			{
				std::cerr << "film: no unit " << name << '\n';
				return;
			}
			if (what == "health")
			{
				l >> u->agent->modified_stats.health;
				return;
			}
			if (what == "hold")
			{
				u->setMission(state, BattleUnitMission::snooze(*u, 100000));
				return;
			}
			if (what == "attack")
			{
				l >> type;
				if (auto t = units.find(type); t != units.end())
				{
					u->fire_aiming_mode = WeaponAimingMode::Auto;
					if (!u->startAttacking(state, {&state, t->second->id}))
					{
						std::cerr << "film: " << name << " cannot attack " << type << '\n';
					}
				}
				return;
			}
			if (what == "move")
			{
				int fx = 0, fy = 1;
				l >> x >> y >> z >> fx >> fy;
				u->missions.clear();
				u->setPosition(state, {x + .5f, y + .5f, z}, true);
				u->goalPosition = u->position;
				u->resetGoal();
				u->setFacing(state, {fx, fy});
				u->goalFacing = u->facing;
				return;
			}
			l >> x >> y >> z;
			u->setMovementMode(what == "go" ? MovementMode::Walking : MovementMode::Running);
			u->setMission(state, BattleUnitMission::gotoLocation(*u, {int(x), int(y), int(z)}));
		}
		else
			std::cerr << "film: what is " << what << "?\n";
	};
	const auto play = [&](int from, int to)
	{
		for (auto e = shot.events.lower_bound(from); e != shot.events.end() && e->first < to; ++e)
			direct(e->second);
	};
	play(-1000000, 0);
	for (int i = 0; i < shot.warm; i++)
		state.update(1);
	Pipe pipe(shot.out);
	auto &r = *fw().renderer;
	double due = 0;
	uint64_t made = 0;
	Film::sink = std::ref(pipe);
	pipe.open = true;
	Pipe before(shot.classic.empty() ? "true" : shot.classic);
	before.open = !shot.classic.empty();
	sp<Surface> small;
	const auto drawClassic = [&](const CityCamera &c)
	{
		const auto size = dpySize;
		const auto where = centerPos;
		const auto level = battle.battleViewZLevel;
		const bool reveal = revealWholeMap;
		dpySize = {shot.w / shot.zoom, shot.h / shot.zoom};
		want3d = scene3d = false;
		revealWholeMap = true;
		battle.battleViewZLevel = std::min(top, battle.size.z);
		centerPos = Vec3<float>(c.center / Vec3<double>{24, 24, 20});
		if (!small)
			small = mksp<Surface>(Vec2<unsigned>(dpySize));
		{
			RendererSurfaceBinding b(r, small);
			BattleTileView::render();
		}
		r.flush();
		enlarge(before, small, shot.zoom, shot.w, shot.h);
		want3d = true;
		revealWholeMap = reveal;
		battle.battleViewZLevel = level;
		centerPos = where;
		dpySize = size;
	};
	for (int i = 0; i < int(shot.keys.size()); i++)
	{
		const auto &k = shot.keys[i];
		ear.frame = i;
		play(i, i + 1);
		due += k.rate / shot.fps;
		while (double(made) < due && state.current_battle)
		{
			state.update(1);
			++made;
		}
		for (auto &[name, p] : Film::stage.poses)
		{
			p.facing += p.spin / shot.fps;
			p.stride = std::fmod(p.stride + p.pace / shot.fps, 1.f);
		}
		if (i % shot.every)
			continue;
		CityCamera camera;
		camera.yaw = k.yaw;
		camera.pitch = k.pitch;
		camera.scale = k.scale;
		camera.center = {k.x, k.y, k.z}; // texels: 24 x 24 x 20 a tile
		if (Film::stage.on)
			camera.center += Vec3<double>{Film::stage.x, Film::stage.y, Film::stage.z} *
			                 Vec3<double>{24, 24, 20};
		else if (shot.follow == "pin")
		{
			// stays where the first alien stood when the shot began
			static Vec3<double> pin;
			if (i == 0 && units.count("a0"))
				pin = Vec3<double>(units["a0"]->position) * Vec3<double>{24, 24, 20};
			camera.center += pin;
		}
		else if (auto followed = units.find(shot.follow); followed != units.end())
			camera.center += Vec3<double>(followed->second->position) * Vec3<double>{24, 24, 20};
		fw().soundBackend->setListenerPosition(
		    Vec3<float>(camera.center / Vec3<double>{24, 24, 20}));
		if (!battlePlugin->scene(r, state, {shot.w, shot.h}, camera, {0, top, walls, true}, *pal,
		                         sceneCount))
		{
			std::cerr << "film: lost the battle at " << i << '\n';
			break;
		}
		if (before.open)
			drawClassic(camera);
	}
	Film::sink = nullptr;
	Film::on = false;
	done();
	std::cerr << "film: done\n";
	return true;
}
} // namespace OpenApoc
