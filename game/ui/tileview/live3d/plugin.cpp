#include "game/ui/tileview/burning.h"
#include "game/ui/tileview/citygl.h"
#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/explorergl.h"
#include "game/ui/tileview/live3d/air.h"
#include "game/ui/tileview/live3d/alien.h"
#include "game/ui/tileview/live3d/fleet.h"
#include "game/ui/tileview/live3d/retry.h"
#include "game/ui/tileview/live3d/toronto.h"
#ifdef __APPLE__
#include <SDL_filesystem.h>
#include <SDL_stdinc.h>
#endif
#include <algorithm>
#include <chrono>
#include <climits>
#include <cstring>
#include <future>
#include <iostream>
#include <string_view>
#include <utility>

namespace
{
using namespace OpenApoc;
using City3D::Point;
using namespace std::chrono_literals;

// These forms can open without a City scene. Keep the context and uploaded meshes for
// the lifetime of the form, independent of the map.
struct Preview
{
	ExplorerGL gl;
	Fleet fleet;
	std::string pack;
	std::unique_ptr<People> people;
	explicit Preview(const char *directory)
	    : fleet(std::string(directory) + "/models.dat"),
	      pack(std::string(directory) + "/battle/models.dat")
	{
	}
};

void *createPreview(const char *directory)
try
{
	auto preview = std::make_unique<Preview>(directory);
	return preview->fleet.empty() ? nullptr : preview.release();
}
catch (...)
{
	return nullptr;
}

int drawPreview(void *instance, const OAPreview *view, int32_t width, int32_t height,
                uint8_t *pixels)
try
{
	auto &preview = *static_cast<Preview *>(instance);
	RestoreContext restore;
	const Vec2<int> size{width, height};
	if (view->look && !preview.people)
		preview.people = std::make_unique<People>(preview.pack);
	return preview.gl.open() && preview.gl.resize(size, 4) &&
	       preview.fleet.preview(*view, size, view->look ? preview.people.get() : nullptr) &&
	       preview.gl.read(reinterpret_cast<Colour *>(pixels));
}
catch (...)
{
	return 0;
}

// Hand-made shapes reach past the parts they stand for, into empty cells and over parts that
// they leave alone. Find the nearest of their own parts for what is there.
std::vector<int> owners(const CityMesh &mesh)
{
	std::vector<int> owner(100000, -1), reach(100000, INT_MAX);
	std::vector<int> touched;
	const auto own = [&](int cell)
	{ return mesh.layout[cell] && mesh.scene.parts[cell] != City3D::Part::Original; };
	for (int cell = 0; cell < 100000; cell++)
		if (own(cell))
		{
			owner[cell] = cell;
			reach[cell] = 0;
		}
	for (const auto &item : mesh.scene.instances)
	{
		item.visit(touched);
		for (int cell : touched)
			for (int other : touched)
			{
				if (!own(other))
					continue;
				const int x = cell % 100 - other % 100, y = cell / 100 % 100 - other / 100 % 100,
				          z = cell / 10000 - other / 10000, distance = x * x + y * y + z * z;
				if (distance < reach[cell])
				{
					reach[cell] = distance;
					owner[cell] = other;
				}
			}
	}
	return owner;
}

// The mesh leaves out what the part above hides. Add the tops of solid tiles under other tiles,
// or the city would be open there when that part goes or fades.
void cover(CityMesh &mesh)
{
	std::vector<bool> solid(mesh.tiles.size());
	for (size_t i = 1; i < solid.size(); i++)
		solid[i] = (mesh.tiles[i].solid >> 15 * 1024).count() == 1024;
	const auto hidden = [&](int p)
	{
		const int id = mesh.layout[p];
		return id && solid[id] && mesh.layout[p + 10000] &&
		       mesh.scene.parts[p] == City3D::Part::Original;
	};
	// A hand-made model may lie in the plane of the ground that it hides. That ground stays a
	// voxel lower.
	const auto low = [&](int p)
	{ return p < 10000 && hidden(p) && mesh.scene.parts[p + 10000] != City3D::Part::Original; };
	for (int p = 0; p < 90000; p++)
	{
		if (!hidden(p))
			continue;
		const Vec3<int> cell{p % 100, p / 100 % 100, p / 10000};
		const int id = mesh.layout[p];
		const auto add = [&](int direction, int plane, int v, int height)
		{
			mesh.faces.push_back({cell, id, direction, plane, 0, v, 32, height, id, 0,
			                      mesh.groundSide(id, direction)});
		};
		if (mesh.scene.parts[p + 10000] == City3D::Part::Original)
			add(4, 16, 0, 32);
		if (!low(p))
			continue;
		add(4, 15, 0, 32);
		// Close the step up to the ground around it.
		if (cell.x > 0 && !low(p - 1))
			add(0, 0, 15, 1);
		if (cell.x < 99 && !low(p + 1))
			add(1, 32, 15, 1);
		if (cell.y > 0 && !low(p - 100))
			add(2, 0, 15, 1);
		if (cell.y < 99 && !low(p + 100))
			add(3, 32, 15, 1);
	}
}

// Paint the paving under a Space Port's fins in its own bluer shades, over the usual one, which
// other places share. buildings.js does the same for the published scenes.
void pave(CityMesh &mesh, std::vector<int> &owner)
{
	std::map<int, sp<City3D::Model>> floors;
	for (const int p : mesh.scene.decks)
	{
		const int t = mesh.layout[p];
		auto &floor = floors[t];
		if (!floor)
		{
			// To the right of the tiles' own pictures the atlas is empty.
			constexpr int width = 67, height = 35;
			const int left = 32 * 80 + 8 + (int(floors.size()) - 1) * 80, top = 8;
			for (int y = 0; y <= 32; y++)
				for (int x = 0; x <= 64; x++)
				{
					// Reach past the diamond without pulling soil into the filtered seams.
					const int edge = (std::abs(x - 32) + 1) / 2;
					const int v = std::max(edge, std::min(y, 32 - edge));
					int c = mesh.tiles[t].sprite[65 * v + x];
					if (!c)
						c = t == 941 ? 22 : 24;
					// Keep the guide lights, crosshairs and dots as they are.
					mesh.scene.atlas[(top + y + 1) * City3D::atlasWidth + left + x + 1] =
					    c == 22 || c == 24 ? c + 1 : c;
				}
			const City3D::Sheet sheet{left, top, width, height};
			mesh.scene.prints.push_back({sheet, t});
			floor = City3D::authored("ground-cover", {{"ground", [&](double u, double v)
			                                           { return sheet(u + 1, v + 1); }}});
			for (auto &quad : floor->quads)
				quad.receiver = t >= 941 ? 2 : 0;
		}
		mesh.scene.instances.push_back(
		    {floor, {p % 100 * 32 + 16, p / 100 % 100 * 32 + 16, p / 10000 * 16 + 16}, 0, 24});
		// It lies just inside the cell above, and goes when the paving does.
		if (p < 90000 && !mesh.layout[p + 10000])
			owner[p + 10000] = p;
	}
}

// A built city and what is worked out from it.
struct City
{
	CityMesh mesh;
	std::vector<City3D::Instance> walls;
	std::vector<int> owner;
	up<CityLightMap> light;
	up<Ground> ground;
	up<Toronto> land; // only if it differs from that of the last city
};

struct View
{
	std::string directory;
	std::vector<OACityTile> tiles;
	std::vector<int> lots;
	std::vector<Colour> palette;
	// The parts in the city being built or shown, and the game's own as of the last frame.
	std::vector<int> requested, built, latest;
	std::vector<int> untouched; // the map before any damage
	bool dimension = false;     // whether that is the Alien Dimension
	up<AlienCity> alien;        // the viewer's scene of it
	Murk murk;
	// The other city, once it was shown. Both stay, so that switching between them is quick.
	up<View> other;
	std::vector<uint8_t> gone;
	std::vector<int> replacements;
	std::chrono::steady_clock::time_point changed;
	std::vector<Colour> day, dusk;
	// The renderer needs the last city once more to see what the new one changes.
	up<City> city, last;
	CityGL gpu;
	up<Fleet> fleet;
	up<Toronto> toronto;
	Air air;
	// The bare land that `toronto` was cut for.
	std::vector<uint8_t> settled;
	// Only the worker touches a city that is being built. A view that closes waits for it here, so
	// all that the worker uses comes before this.
	std::future<up<City>> pending;
	std::future<void> freed;
	bool failed = false;
	SceneRetry retry;
	// The last picture, what it showed and how each object was drawn.
	const Colour *pixels = nullptr;
	std::vector<double> shown;
	std::vector<std::pair<int32_t, Vec3<float>>> drawnAs;
	uint64_t revision = 0;

	explicit View(const char *directory) : directory(directory) {}

	// The city can do without its surroundings. They depend on which of the five city maps this is,
	// but not on what falls in it, or a loaded game would get other ruins.
	up<Toronto> settle(const std::vector<Toronto::Hit> &hits)
	{
		if (!settled.empty())
			return nullptr;
		settled = Toronto::openLand(untouched);
		try
		{
			return mkup<Toronto>(directory + "/toronto.bin", settled, hits);
		}
		catch (const std::exception &e)
		{
			std::cerr << "Live 3D: No land around the city. " << e.what() << '\n';
			return nullptr;
		}
	}

	static Toronto::Hit hit(const OARuinHit &from)
	{
		return {{from.position[0], from.position[1], from.position[2]}, from.power};
	}

	// Building a city takes longer than a frame. Until the first is ready the game draws the
	// classic one. After that the old city stays, without the parts that are gone, until the
	// new one can replace it.
	bool ready(const OASceneFrame &frame)
	{
		const auto &city = frame.city;
		const auto now = std::chrono::steady_clock::now();
		bool moved = latest.empty() || !std::equal(latest.begin(), latest.end(), city.layout);
		if (moved)
		{
			latest.assign(city.layout, city.layout + 100000);
			changed = now;
		}
		// A collapse changes the city many times. Build it once, when that is over. A paused game
		// may hold a building up long after the hit that brings it down.
		const bool canReplace = !this->city || !frame.collapsing;
		if (requested != latest && !pending.valid() && canReplace &&
		    (!this->city || now - changed > 1s))
		{
			if (tiles.empty())
			{
				tiles.assign(city.tiles, city.tiles + 960);
				lots.assign(city.lots, city.lots + city.lotCount * 4);
				day.resize(256);
				dusk.resize(256);
				std::memcpy(day.data(), frame.dayPalette, 256 * 4);
				std::memcpy(dusk.data(), frame.duskPalette, 256 * 4);
				untouched.assign(frame.untouched, frame.untouched + 100000);
				dimension = frame.dimension;
			}
			requested = latest;
			std::vector<Toronto::Hit> hits;
			std::transform(frame.ruinHits, frame.ruinHits + frame.ruinHitCount,
			               std::back_inserter(hits), hit);
			pending =
			    std::async(std::launch::async,
			               [this, layout = requested, hits = std::move(hits)]
			               {
				               auto next = mkup<City>();
				               if (!dimension)
					               next->land = settle(hits);
				               auto &mesh = next->mesh;
				               if (dimension)
				               {
					               if (!alien)
						               alien = mkup<AlienCity>(this->directory + "/city-alien.bin",
						                                       tiles.data(), untouched);
					               mesh = alien->build(layout);
					               next->owner = alien->owner;
					               const auto cleared = alien->cleared(layout);
					               next->light = mkup<CityLightMap>(mesh, day, dusk, &cleared);
					               next->ground = mkup<Ground>(mesh);
					               return next;
				               }
				               loadCityTiles(mesh, tiles.data(), lots.data(), int(lots.size() / 4));
#ifdef __APPLE__
				               if (auto *folder = SDL_GetPrefPath("OpenApoc", "OpenApoc"))
				               {
					               mesh.patchCache = std::string(folder) + "city-patches.bin";
					               SDL_free(folder);
				               }
#endif
				               mesh.layout = layout;
				               mesh.build(untouched);
				               for (const auto &item : mesh.scene.instances)
					               if (item.emitsCurtain())
						               next->walls.push_back(item);
				               cover(mesh);
				               next->owner = owners(mesh);
				               pave(mesh, next->owner);
				               next->light = mkup<CityLightMap>(mesh, day, dusk);
				               next->ground = mkup<Ground>(mesh);
				               return next;
			               });
		}
		// The new city lacks the parts that are still falling. In the first they are sprites.
		if (canReplace && pending.valid() && pending.wait_for(0ms) == std::future_status::ready)
		{
			last = std::exchange(this->city, pending.get());
			if (this->city->land)
			{
				toronto = std::move(this->city->land);
				// The last ones took what was fired since.
				while (toronto->strikes < frame.ruinHitCount)
					toronto->strike(hit(frame.ruinHits[toronto->strikes]));
			}
			built = requested;
			moved = true;
			if (!fleet)
				fleet = mkup<Fleet>(directory + "/models.dat");
			// Without models the classic view shows more than a city of sprites.
			failed = fleet->empty();
		}
		if (this->city && moved)
		{
			if (alien)
				gone = alien->standing(latest, built);
			else
			{
				gone.resize(100000);
				for (int i = 0; i < 100000; i++)
					gone[i] = built[i] && latest[i] != built[i] ? 2 : latest[i] ? 1 : 0;
			}
			replacements.clear();
			for (int i = 0; i < 100000; i++)
				if (built[i] && latest[i] && built[i] != latest[i])
					replacements.push_back(i);
			this->city->light->updateLamps(gone);
			shown.clear();
		}
		return this->city && !failed;
	}

	// Everything the picture depends on. Rain and storms never hold still.
	static std::vector<double> contents(const OASceneFrame &frame, const Fleet::Fire &fire)
	{
		std::vector<double> all{frame.yaw,
		                        frame.pitch,
		                        frame.scale,
		                        frame.center[0],
		                        frame.center[1],
		                        frame.center[2],
		                        frame.dynamic ? frame.hour : 0,
		                        double(frame.city.width),
		                        double(frame.city.height),
		                        double(frame.city.dusk),
		                        double(frame.dynamic)};
		const auto add = [&](const float *values, int count)
		{ all.insert(all.end(), values, values + count); };
		const auto name = [&](const char *text)
		{ all.push_back(double(text ? std::hash<std::string_view>{}(text) >> 11 : 0)); };
		for (int i = 0; i < frame.objectCount; i++)
		{
			const auto &object = frame.objects[i];
			add(object.position, 3);
			for (auto value :
			     {object.facing, object.bank, object.pitch, object.thrust, object.burner,
			      object.health, object.shield, object.hit, float(object.aiming), object.shadow})
				all.push_back(value);
			all.insert(all.end(), object.tint, object.tint + 4);
			name(object.id); // breaks depth ties between vehicles
			name(object.type);
			all.push_back(object.crossing);
			all.push_back(object.crossed);
			all.push_back(object.road); // stands on the ground and follows its slope
			all.push_back(object.mountCount);
			for (int k = 0; k < object.mountCount; k++)
			{
				name(object.mounts[k].type);
				all.push_back(object.mounts[k].slot);
				all.push_back(object.mounts[k].shot);
				if (auto found = fire.find(&object.mounts[k]); found != fire.end())
				{
					add(found->second->target, 3);
					all.push_back(found->second->barrel);
					all.push_back(found->second->rounds);
				}
			}
			const auto picture = [&](const OASprite &sprite)
			{ all.insert(all.end(), {double(sprite.key), double(sprite.x), double(sprite.y)}); };
			picture(object.sprite);
			if (const auto *walker = object.walker)
			{
				all.insert(all.end(), {double(walker->action), double(walker->phase)});
				picture(walker->shadow);
				picture(walker->lower);
				if (walker->action == OA_WALKER_IDLE)
					all.push_back(frame.seconds);
			}
			// Fans, flames and gates move by the clock, and so do the devices of the player's
			// craft.
			if (object.thrust > 0 || Fleet::isGate(object) ||
			    (object.type && object.mountCount >= 0))
				all.push_back(frame.seconds);
		}
		for (int i = 0; i < frame.fadeCount; i++)
			all.insert(all.end(), {double(frame.fades[i].number), frame.fades[i].opacity});
		for (int i = 0; i < frame.lightCount; i++)
		{
			const auto &light = frame.lights[i];
			for (auto values : {light.position, light.tail, light.color})
				add(values, 3);
			all.push_back(light.radius);
		}
		const auto colours = frame.dynamic ? frame.dayPalette : frame.city.palette;
		all.insert(all.end(), colours, colours + 252 * 4);
		return all;
	}

	// The view of the city in this frame.
	View &of(bool dimension)
	{
		if (latest.empty() || this->dimension == dimension)
			return *this;
		if (!other)
			other = mkup<View>(directory.c_str());
		return *other;
	}

	bool scene(OASceneFrame &frame, OATileImage &image, const Fleet::Fire &fire)
	{
		if (failed || !ready(frame))
			return false;
		if (toronto && toronto->advance(frame.seconds))
			shown.clear();
		auto now = contents(frame, fire);
		const bool still = !frame.dynamic || (frame.weather == OA_CLEAR && !alien);
		bool cached = still && now == shown;
#ifdef LIVE3D_METAL
		if (cached && !pixels)
			cached = gpu.publish();
#endif
		if (cached)
		{
			for (int i = 0; i < frame.objectCount; i++)
			{
				auto &object = frame.objects[i];
				const auto &[kind, at] = drawnAs[i];
				object.drawn = kind;
				std::copy_n(&at.x, 3, object.drawCenter);
			}
			image = picture(frame);
			return true;
		}
		const auto &view = frame.city;
		const Vec2<int> size{view.width, view.height};
		CityCamera camera;
		camera.yaw = frame.yaw;
		camera.pitch = frame.pitch;
		camera.scale = frame.scale;
		const Vec3<double> focus{frame.center[0], frame.center[1], frame.center[2]};
		// The renderer clips 5000 units before and behind the center. The whole city is nearer
		// than that from any point in it, so nothing is ever cut open.
		camera.center = focus;
		CityLight light;
		const bool dynamic = frame.dynamic;
		if (dynamic)
		{
			light = CityLight::at(frame.hour, frame.weather != OA_CLEAR);
			for (int i = 0; i < frame.lightCount; i++)
			{
				const auto &shot = frame.lights[i];
				const auto point = [](const float *v) { return Vec3<float>{v[0], v[1], v[2]}; };
				light.sources.push_back(
				    {point(shot.position), point(shot.tail), shot.radius, point(shot.color), 1});
			}
			for (int i = 0; i < frame.objectCount && light.sources.size() < 8; i++)
			{
				const auto &object = frame.objects[i];
				if (!Fleet::isWreckPlume(object))
					continue;
				const auto p = object.position;
				const float glow = Burning::draft(frame.seconds, Burning::source(p));
				light.sources.push_back({{p[0], p[1], p[2] + glow * 6},
				                         {0, 0, 0},
				                         94,
				                         {glow * 1.85f, glow * .67f, glow * .13f},
				                         1});
			}
		}
		// The last four entries pulse for UI indicators. A change repaints every texture.
		palette.resize(256);
		std::memcpy(palette.data(), dynamic ? frame.dayPalette : view.palette, 252 * 4);
		pixels = nullptr;
		// Parts fall as pieces of the city, if it was built with them.
		std::vector<CityGL::Falling> falling;
		for (int i = 0; i < frame.objectCount; i++)
		{
			auto &object = frame.objects[i];
			// What the alien scene built from tiles is gone in either half.
			if (!object.cell || latest[object.cell - 1] ||
			    (gone[object.cell - 1] != 2 &&
			     (!alien || gone[AlienCity::cells + object.cell - 1] != 2)))
				continue;
			const int cell = object.cell - 1;
			// A part has a second picture when something hangs over it.
			if (falling.empty() || falling.back().cell != cell)
			{
				const float drop = cell / 10000 * 16 + 8 - object.position[2];
				// The viewer's shape of it, which stays in the scene, unless it had become
				// another tile.
				if (alien && (!built[cell] || alien->intact(cell, built)))
					falling.push_back({AlienCity::cells + cell, drop});
				falling.push_back({cell, drop});
			}
			object.sprite.rgba = nullptr;
		}
		const std::vector<OAFade> fades(frame.fades, frame.fades + frame.fadeCount);
		bool drawn = false;
		const std::function<void()> objects = [&]
		{
			auto lamp = light;
			if (alien)
			{
				// Little of the day gets through the murk, see relight() in renderer.js.
				lamp.sky *= Vec3<float>{.66f, .61f, .74f};
				lamp.sunColor *= Vec3<float>{.66f, .52f, .6f};
				lamp.ground = lamp.sky * .38f;
			}
			drawn = fleet->draw(frame, camera, dynamic ? &lamp : nullptr, *city->ground, fire,
			                    replacements);
			if (drawn && !city->walls.empty())
				fleet->drawCurtain(frame, camera, city->walls, built);
		};
		bool finished = true;
		const std::function<void(const std::array<unsigned, 3> &)> finish =
		    [&](const std::array<unsigned, 3> &targets)
		{
			finished = air.draw(
			    targets, camera, frame, light, *city->light,
			    [&]
			    {
				    // The gates shine through the murk.
				    return (!alien || murk.draw(camera, size, light.night)) &&
				           fleet->drawGates(frame, camera);
			    },
			    alien ? 1 : 0);
		};
		if (!gpu.render(city->mesh, camera, size, palette, nullptr,
		                {CityMesh::Style::Upscaled, true, !dynamic && view.dusk, nullptr, &objects,
		                 dynamic ? &light : nullptr, city->light.get(), focus, &finish, &pixels,
		                 &gone, &city->owner, &falling, frame.faded, &fades, toronto.get()}) ||
		    !drawn || !finished)
		{
			std::cerr << "Live 3D: scene unavailable, using the classic view\n";
			shown.clear();
			pixels = nullptr;
			air = Air{};
			murk = Murk{};
			fleet.reset();
			gpu = CityGL{};
			failed = !retry.again();
			if (!failed)
			{
				fleet = mkup<Fleet>(directory + "/models.dat");
				failed = fleet->empty();
			}
			return false;
		}
		retry.success();
		// Freeing a city takes milliseconds.
		if (last)
			freed =
			    std::async(std::launch::async, [old = std::move(last)]() mutable { old.reset(); });
		shown = still ? std::move(now) : std::vector<double>{};
		drawnAs.clear();
		for (int i = 0; i < frame.objectCount; i++)
		{
			const auto &object = frame.objects[i];
			const auto *at = object.drawCenter;
			drawnAs.emplace_back(object.drawn, Vec3<float>{at[0], at[1], at[2]});
		}
		++revision;
		image = picture(frame);
		return true;
	}

	int strike(Vec3<float> from, Vec3<float> to, float power, Vec3<float> &at)
	{
		if (!toronto)
			return other ? other->strike(from, to, power, at) : OA_STRUCK_NOTHING;
		const auto struck = toronto->trace(from, to, at);
		if (struck != Toronto::Ruin)
			return struck == Toronto::Earth ? OA_STRUCK_GROUND : OA_STRUCK_NOTHING;
		// The save has to give back exactly this place, also in the game's units.
		at = glm::round(at * 16.f) / 16.f;
		return power > 0 && toronto->strike({at, power}) ? OA_STRUCK_COLLAPSE : OA_STRUCK_RUIN;
	}

	OATileImage picture(const OASceneFrame &frame) const
	{
		return {reinterpret_cast<const uint8_t *>(pixels),
		        frame.city.width,
		        frame.city.height,
		        0,
		        0,
		        revision};
	}
};

void *create(const char *directory)
{
	try
	{
		return new View(directory);
	}
	catch (...)
	{
		return nullptr;
	}
}
void destroy(void *instance) { delete static_cast<View *>(instance); }
int muzzle(void *instance, int32_t alien, const OASceneObject *hull, const OAFire *fire, float *tip)
{
	try
	{
		auto &view = static_cast<View *>(instance)->of(alien);
		return view.fleet && view.fleet->muzzle(*hull, *fire, *view.city->ground, tip);
	}
	catch (...)
	{
		return 0;
	}
}
int firingScene(void *instance, OASceneFrame *frame, OATileImage *image, const OAFire *fire,
                int32_t count)
{
	auto *view = static_cast<View *>(instance);
	try
	{
		view = &view->of(frame->dimension);
		Fleet::Fire mounts;
		for (int i = 0; i < count; i++)
			mounts.emplace(fire[i].mount, &fire[i]);
		return view->scene(*frame, *image, mounts);
	}
	catch (const std::exception &e)
	{
		std::cerr << "Live 3D: " << e.what() << '\n';
		view->failed = true;
		return 0;
	}
}
int scene(void *instance, OASceneFrame *frame, OATileImage *image)
{
	return firingScene(instance, frame, image, nullptr, 0);
}
int strike(void *instance, const float from[3], const float to[3], float power, float at[3])
{
	Vec3<float> place{0, 0, 0};
	const int struck = static_cast<View *>(instance)->strike({from[0], from[1], from[2]},
	                                                         {to[0], to[1], to[2]}, power, place);
	for (int i = 0; i < 3; i++)
		at[i] = place[i];
	return struck;
}
} // namespace

#ifdef _WIN32
#define OA_EXPORT __declspec(dllexport)
#else
#define OA_EXPORT __attribute__((visibility("default")))
#endif
extern "C" OA_EXPORT const OATileRendererV5 *openapoc_tile_renderer_v5()
{
	static const OATileRendererV5 api{
	    sizeof(OASceneFrame), sizeof(OASceneObject), create, destroy, scene, strike};
	return &api;
}

extern "C" OA_EXPORT const OATileFireV1 *openapoc_tile_fire_v1()
{
	static const OATileFireV1 api{muzzle, firingScene};
	return &api;
}

extern "C" OA_EXPORT const OAModelPreviewV1 *openapoc_model_preview_v1()
{
	static const OAModelPreviewV1 api{createPreview, [](void *instance)
	                                  { delete static_cast<Preview *>(instance); }, drawPreview};
	return &api;
}
