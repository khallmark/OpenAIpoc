#include "hooks.h"
#include "game/ui/tileview/citymesh.h"
#include <SDL_keycode.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <glm/glm.hpp>
#include <map>
#include <memory>
#include <string>
namespace
{
using namespace OpenApoc;
constexpr double pi = 3.141592653589793;
Vec3<float> vec(const float *p) { return {p[0], p[1], p[2]}; }
void put(float *p, Vec3<float> v)
{
	p[0] = v.x;
	p[1] = v.y;
	p[2] = v.z;
}
struct LiveView
{
	void *native = nullptr;
	bool battle = false, enabled = true, walls = true;
	bool left = false, right = false, up = false, down = false, reset = false;
	CityCamera camera{45, 30, {0, 0, 0}, std::sqrt(2.)};
	Vec2<double> half{}, pointer{};
	Vec3<double> offset{0, 0, 0};
	double zoom = 1;
	std::chrono::steady_clock::time_point last{};
	Vec3<double> tileSize() const
	{
		return battle ? Vec3<double>{24, 24, 40} : Vec3<double>{32, 32, 16};
	}
	Vec3<double> border() const { return battle ? Vec3<double>{0, 0, 0} : Vec3<double>{20, 20, 1}; }
	Vec3<double> world(Hooks::OAPoint3 p) const
	{
		return (Vec3<double>{p.x, p.y, p.z} - border()) * tileSize();
	}
	void advance(Hooks::OAPoint3 center, int width, int height)
	{
		const auto now = std::chrono::steady_clock::now();
		const double dt = std::min(.1, std::chrono::duration<double>(now - last).count());
		last = now;
		half = {width / 2, height / 2};
		if (reset)
		{
			camera.resetAngles();
			camera.scale = std::sqrt(2.);
			offset = {0, 0, 0};
			reset = false;
		}
		camera.orbit((right - left) * dt * 90, (up - down) * dt * 45);
		camera.center = world(center) + offset;
		if (zoom != 1)
		{
			const auto at = camera.plane(pointer - half, camera.center.z);
			camera.scale = std::clamp(camera.scale * zoom, std::sqrt(2.) / 4, 18.);
			offset += at - camera.plane(pointer - half, camera.center.z);
			camera.center = world(center) + offset;
			zoom = 1;
		}
	}
	bool dynamic = true;
	int weather = OA_RAIN;
	struct Motion
	{
		float facing;
		int shield;
		double time, struck;
	};
	std::map<std::string, Motion> previous;
	std::map<uint64_t, Vec3<float>> glows;
	// The hue of a picture's bright pixels, fading as they become few.
	Vec3<float> glow(const OASprite &sprite)
	{
		auto [found, added] = glows.emplace(sprite.key, Vec3<float>{0, 0, 0});
		auto &color = found->second;
		if (!added || !sprite.rgba)
			return color;
		float area = 0;
		for (int i = 0; i < sprite.width * sprite.height; i++)
		{
			auto pixel = sprite.rgba + i * 4;
			const int peak = std::max({pixel[0], pixel[1], pixel[2]});
			// Smoke is grey and dark. It only hides light.
			if (!pixel[3] || peak < 150)
				continue;
			const float weight = float(peak - 149) / 106;
			area += weight;
			color += Vec3<float>{pixel[0], pixel[1], pixel[2]} * (weight / peak);
		}
		if (area > 0)
			color *= std::min(1.f, area / 24) / area;
		return color;
	}
	int draw(const Hooks::OASceneFrame &f, OATileImage &out)
	{
		const auto &c = f.city;
		const Vec2<int> size{c.width, c.height};
		std::vector<OASceneObject> objects;
		std::vector<OALight> lights, flames;
		decltype(previous) next;
		const Vec3<float> tile{32, 32, 16};
		for (int i = 0; i < f.objectCount; i++)
		{
			const auto &v = f.objects[i];
			auto screen = camera.project(vec(v.position));
			double margin = 160 * camera.scale;
			if (!v.cell && (std::abs(screen.x) > size.x / 2 + margin ||
			                std::abs(screen.y) > size.y / 2 + margin))
				continue;
			auto *object = &objects.emplace_back();
			put(object->position, vec(v.position));
			object->cell = v.cell;
			object->sprite = v.sprite;
			object->shadow = v.ground;
			std::fill_n(object->tint, 4, 255);
			if (v.kind != Hooks::OA_VEHICLE)
			{
				if (v.kind == Hooks::OA_EFFECT || v.kind == Hooks::OA_PROJECTILE)
				{
					auto color = glow(v.sprite);
					if (color != Vec3<float>{0, 0, 0})
					{
						auto &l = lights.emplace_back();
						put(l.position, vec(v.position));
						put(l.tail, vec(v.tail));
						put(l.color, color);
						l.radius = v.kind == Hooks::OA_EFFECT ? 110 : 70;
					}
				}
				continue;
			}
			object->id = v.id;
			object->road = v.road;
			object->health = v.health;
			object->facing = v.facing;
			auto velocity = vec(v.velocity);
			float speed = glm::length(velocity);
			object->thrust = speed > 0 ? .3f + .6f * std::min(1.f, speed / 15) : 0;
			object->burner = v.road ? 0 : glm::smoothstep(7.f, 14.f, speed);
			auto last = previous.find(v.id);
			double struck = -1;
			if (last != previous.end() && f.seconds >= last->second.time)
			{
				const auto &old = last->second;
				double elapsed = f.seconds - old.time;
				if (v.road)
				{
					float limit = float(elapsed * pi / 1.5);
					object->facing =
					    old.facing +
					    std::clamp(float(std::remainder(v.facing - old.facing, 2 * pi)), -limit,
					               limit);
				}
				if (elapsed < 1)
					struck = v.shield < old.shield ? f.seconds : old.struck;
			}
			next[v.id] = {object->facing, v.shield, f.seconds, struck};
			if (v.road)
			{
				auto flat = std::hypot(velocity.x, velocity.y);
				if (flat > 0)
					object->pitch = std::atan2(velocity.z * std::sqrt(2.f / 3), flat);
			}
			else
			{
				object->bank = v.banking == Hooks::OA_LEFT    ? .35f
				               : v.banking == Hooks::OA_RIGHT ? -.35f
				                                              : 0;
				object->pitch = v.banking == Hooks::OA_ASCENDING    ? .24f
				                : v.banking == Hooks::OA_DESCENDING ? -.24f
				                                                    : 0;
			}
			if (v.cloaked)
				object->tint[3] = 95;
			else if (v.stunned)
				object->tint[0] = object->tint[1] = 128;
			if (v.stunned || v.falling || v.crashed)
				continue;
			object->type = v.type;
			object->mounts = v.mounts;
			object->mountCount = v.mountCount;
			object->aiming = v.aiming;
			if (v.cloakSeconds > 0 && v.cloakSeconds < .6f)
				object->tint[3] = uint8_t(95 + 160 * glm::smoothstep(0.f, .6f, v.cloakSeconds));
			if (v.maxShield > 0)
			{
				object->shield = std::clamp(float(v.shield) / v.maxShield, 0.f, 1.f);
				if (struck >= 0)
					object->hit = std::exp(-5 * (f.seconds - struck));
			}
			if (v.engine && object->burner > 0)
			{
				const auto at = object->position;
				const float x = -std::sin(v.facing) * tile.x, y = std::cos(v.facing) * tile.y,
				            power =
				                object->burner * (1 + 2 * object->burner) * object->tint[3] / 255;
				flames.push_back({{at[0] + x * .5f, at[1] + y * .5f, at[2]},
				                  {x * .7f, y * .7f, 0},
				                  {1.8f * power, .8f * power, .18f * power},
				                  140 + 80 * object->burner});
			}
		}
		previous = std::move(next);
		// Light that stays outside the picture must not use up a place. See reach() in citygl.cpp.
		const auto outside = [&](const OALight &light)
		{
			const Vec3<double> at{light.position[0], light.position[1], light.position[2]},
			    tail{light.tail[0], light.tail[1], light.tail[2]};
			const auto a = camera.project(at), b = camera.project(at + tail);
			const double x = size.x * .5 + light.radius * camera.scale + 1,
			             y = size.y * .5 + light.radius * camera.scale + 1;
			return std::min(a.x, b.x) >= x || std::max(a.x, b.x) <= -x || std::min(a.y, b.y) >= y ||
			       std::max(a.y, b.y) <= -y;
		};
		for (auto *list : {&lights, &flames})
			list->erase(std::remove_if(list->begin(), list->end(), outside), list->end());
		// The brightest lights near the middle of the view, as many as the shaders take.
		constexpr size_t most = 8;
		const auto strength = [&](const OALight &light)
		{
			const Vec3<double> away{light.position[0] - camera.center.x,
			                        light.position[1] - camera.center.y, 0};
			return std::max({light.color[0], light.color[1], light.color[2]}) * light.radius /
			       (100 + std::hypot(away.x, away.y));
		};
		const auto brighter = [&](const OALight &a, const OALight &b)
		{ return strength(a) > strength(b); };
		std::sort(lights.begin(), lights.end(), brighter);
		// Engines take what shots and blasts leave, but the strongest always keeps its place: its
		// light would flicker in a heavy fight while the flame burns on.
		std::sort(flames.begin(), flames.end(), brighter);
		if (!flames.empty() && lights.size() >= most)
			lights.resize(most - 1);
		lights.insert(lights.end(), flames.begin(), flames.end());
		if (lights.size() > most)
			lights.resize(most);
		OASceneFrame frame{{c.tiles, c.layout, c.lots, c.lotCount, c.palette,
		                    f.hour < 6 || f.hour >= 18, c.width, c.height, 0, 0},
		                   camera.yaw,
		                   camera.pitch,
		                   camera.scale,
		                   {camera.center.x, camera.center.y, camera.center.z},
		                   objects.data(),
		                   int(objects.size()),
		                   dynamic,
		                   weather,
		                   f.hour,
		                   f.dayPalette,
		                   f.duskPalette,
		                   lights.data(),
		                   int(lights.size()),
		                   f.seconds};
		return openapoc_tile_renderer_v2()->scene(native, &frame, &out);
	}
};
struct Hue
{
	Vec3<float> color{1, 1, 1};
	float light = 1, radius = 0;
};
Hue hue(const OASprite &s)
{
	Hue hue;
	auto pixel = s.rgba;
	if (!pixel)
		return hue;
	// The strong colours count most, or a white core would hide the orange around it.
	Vec3<float> sum{0, 0, 0};
	float light = 0;
	int count = 0;
	for (size_t i = 0; i < size_t(s.width) * s.height; i++, pixel += 4)
	{
		if (!pixel[3])
			continue;
		const Vec3<float> c{pixel[0], pixel[1], pixel[2]};
		const float most = std::max({c.x, c.y, c.z}), least = std::min({c.x, c.y, c.z});
		sum += c * (most - least + 1);
		light += most / 255;
		count++;
	}
	if (const float peak = std::max({sum.x, sum.y, sum.z}); peak > 0)
		hue.color = sum / peak;
	if (count)
	{
		hue.light = light / count;
		hue.radius = std::sqrt(count / pi);
	}
	return hue;
}
int drawBattle(LiveView &view, const Hooks::OABattleFrame &f, OATileImage &out)
{
	OABattleFrame frame{};
	std::string set;
	auto identify = [&](const char *id, int &kind, int &number)
	{
		char name[128], code[3];
		if (std::sscanf(id, "BATTLEMAPPART_%127[^_]_%2[^_]_%d", name, code, &number) != 3 ||
		    number < 0 || number > 255)
			return false;
		if (set.empty())
			set = name;
		if (set != name)
			return false;
		std::string k = code;
		kind = k == "GD" ? 0 : k == "LW" ? 1 : k == "RW" ? 2 : k == "FT" ? 3 : -1;
		return kind >= 0;
	};
	std::vector<OABattlePart> parts;
	std::vector<OAMovingPart> moving;
	for (int i = 0; i < f.partCount; i++)
	{
		auto &p = f.parts[i];
		int k, n;
		if (!identify(p.type, k, n))
			return 0;
		parts.push_back({p.x, p.y, p.z, uint8_t(k), uint8_t(n)});
	}
	if (parts.empty())
		return 0;
	for (int i = 0; i < f.movingCount; i++)
	{
		auto &p = f.moving[i];
		auto &m = moving.emplace_back();
		if (!identify(p.type, m.kind, m.number))
			return 0;
		put(m.position, vec(p.position));
		m.open = p.open;
	}
	const Vec3<float> TEXELS{24, 24, 20};
	std::vector<OACloud> clouds;
	std::vector<OALight> lights;
	std::vector<OAShot> shots;
	auto shine = [&](Vec3<float> from, Vec3<float> to, Vec3<float> color, float radius)
	{
		OALight light{};
		put(light.position, from * TEXELS);
		put(light.tail, (to - from) * TEXELS);
		put(light.color, color);
		light.radius = radius;
		lights.push_back(light);
	};
	const Vec3<float> flame{1, .5f, .16f};

	std::vector<OABattleUnit> units;
	for (int i = 0; i < f.unitCount; i++)
	{
		auto &u = f.units[i];
		auto &o = units.emplace_back();
		o.type = u.type;
		o.look = u.look;
		std::copy_n(u.armour, 5, o.armour);
		o.item = u.item;
		put(o.position, vec(u.position));
		o.facing = u.facing;
		o.body = u.body;
		o.nextBody = u.nextBody;
		o.hand = u.hand;
		o.nextHand = u.nextHand;
		o.bodyDone = u.bodyDone;
		o.handDone = u.handDone;
		o.gait = u.gait;
		o.stride = u.stride;
		auto to = vec(u.targetDelta);
		o.aim = std::atan2(to.z * 1.361f, std::hypot(to.x, to.y));
		o.phase = float(std::hash<std::string>{}(u.id) % 1000) / 100;
		o.ground = u.ground < 0                   ? -1
		           : u.position[2] - u.ground < 3 ? u.position[2]
		                                          : u.ground + 1.5f;
		o.large = u.large;
		o.cloaked = u.cloaked;
		o.lift = u.lift;
		if (u.burning)
		{
			auto pos = vec(u.position);
			OACloud cloud{OA_FIRE, {}, 10, {flame.x, flame.y, flame.z}, .8f, .5f, o.phase / 10};
			put(cloud.position, pos);
			clouds.push_back(cloud);
			shine(pos / TEXELS, pos / TEXELS, flame, 60);
		}
	}
	std::vector<OABattleItem> items;
	for (int i = 0; i < f.itemCount; i++)
	{
		auto &item = f.items[i];
		auto &o = items.emplace_back();
		o.type = item.type;
		put(o.position, vec(item.position));
		o.facing = std::fmod((item.position[0] * 1.7f + item.position[1] * 2.9f) / 24, 2 * pi);
	}
	for (int i = 0; i < f.effectCount; i++)
	{
		auto &effect = f.effects[i];
		auto pos = vec(effect.position) / TEXELS;
		if (effect.kind != Hooks::OA_DOODAD)
		{
			bool fire = effect.kind == Hooks::OA_FIRE;
			// A fire starts small, burns full at stage one and dies out at eleven.
			const float strength =
			    fire ? 1 - std::abs(float(effect.age) / 10 - 1) / 11
			         : 1 - std::min(1.f, float(effect.age) / float(std::max(1u, effect.lifetime))) *
			                   .6f;
			OACloud cloud{};
			cloud.kind = fire ? OA_FIRE : OA_SMOKE;
			put(cloud.position, pos * TEXELS);
			cloud.radius = fire ? 11 + 5 * strength : 15;
			const auto shade = fire ? Hue{} : hue(effect.sprite);
			const auto color = fire ? flame : shade.color * shade.light;
			put(cloud.color, color);
			cloud.alpha = fire ? .6f + .4f * strength : strength;
			cloud.age = 1 - strength;
			cloud.seed = std::fmod(pos.x * .37f + pos.y * .71f, 1.f);
			clouds.push_back(cloud);
			if (fire)
				shine(pos + Vec3<float>{0, 0, .3f}, pos + Vec3<float>{0, 0, .3f},
				      flame * (.4f + .6f * strength), 70);
		}
		else
		{
			const auto [color, light, radius] = hue(effect.sprite);
			OACloud cloud{};
			cloud.kind = OA_BLAST;
			put(cloud.position, pos * TEXELS);
			// The classic view shows a texel along the ground as 1.41 pixels.
			cloud.radius = radius / 1.41f;
			put(cloud.color, color);
			cloud.age =
			    effect.lifetime > 0 ? std::min(1.f, float(effect.age) / effect.lifetime) : 0;
			cloud.alpha = light;
			cloud.seed = std::fmod(pos.x * .37f + pos.y * .71f, 1.f);
			clouds.push_back(cloud);
			shine(pos, pos, color * light * (1 - cloud.age), 30 + cloud.radius * 4);
		}
	}
	for (int i = 0; i < f.shotCount; i++)
	{
		auto &s = f.shots[i];
		auto color = hue(s.sprite).color;
		auto head = vec(s.to) / TEXELS, tail = vec(s.from) / TEXELS;
		OAShot o{};
		put(o.from, tail * TEXELS);
		put(o.to, head * TEXELS);
		put(o.color, color);
		o.width = s.missile ? 1.6f : .8f;
		shots.push_back(o);
		shine(head, tail, color, 70);
	}

	// The brightest lights near the middle of the view, as many as the shaders take.
	const Vec3<float> middle = view.camera.center / Vec3<double>{1, 1, 2};
	auto strength = [&](const OALight &light)
	{
		const float x = light.position[0] - middle.x, y = light.position[1] - middle.y;
		return std::max({light.color[0], light.color[1], light.color[2]}) * light.radius /
		       (100 + std::hypot(x, y));
	};
	std::stable_sort(lights.begin(), lights.end(),
	                 [&](const OALight &a, const OALight &b) { return strength(a) > strength(b); });
	if (lights.size() > 8)
		lights.resize(8);

	frame.tileset = set.c_str();
	std::copy_n(f.size, 3, frame.size);
	frame.revision = f.revision;
	frame.parts = parts.data();
	frame.partCount = int(parts.size());
	frame.moving = moving.data();
	frame.movingCount = int(moving.size());
	frame.units = units.data();
	frame.unitCount = int(units.size());
	frame.items = items.data();
	frame.itemCount = int(items.size());
	frame.clouds = clouds.data();
	frame.cloudCount = int(clouds.size());
	frame.shots = shots.data();
	frame.shotCount = int(shots.size());
	frame.lights = lights.data();
	frame.lightCount = int(lights.size());
	frame.yaw = view.camera.yaw;
	frame.pitch = view.camera.pitch;
	frame.scale = view.camera.scale;
	frame.center[0] = view.camera.center.x;
	frame.center[1] = view.camera.center.y;
	frame.center[2] = view.camera.center.z / 2;
	frame.level = f.level;
	frame.solo = f.solo;
	frame.walls = view.walls;
	frame.width = f.width;
	frame.height = f.height;
	frame.seconds = f.seconds;
	if (!openapoc_battle_renderer_v1()->scene(view.native, &frame, &out))
		return 0;
	auto drawn = [](const auto &o) { return o.drawn == OA_DRAWN_MODEL; };
	return std::all_of(units.begin(), units.end(), drawn) &&
	       std::all_of(items.begin(), items.end(), drawn);
}
} // namespace
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif
namespace Hooks
{
namespace
{
int input(void *instance, const OAInputEvent *e)
{
	auto &v = *static_cast<LiveView *>(instance);
	const bool press = e->kind == OA_KEY_DOWN;
	if (e->kind == OA_CANCEL || e->key == SDLK_g)
	{
		if (press)
			v.enabled = !v.enabled;
		v.left = v.right = v.up = v.down = false;
		v.zoom = 1;
		v.reset = false;
		return 1;
	}
	if (!v.enabled)
		return 0;
	if (e->kind == OA_WHEEL)
	{
		v.zoom *= std::exp(std::clamp(.2 * e->wheel, -.65, .65));
		v.pointer = {e->x, e->y};
		return 1;
	}
	if (e->key == (v.battle ? SDLK_z : SDLK_q))
		v.left = press;
	else if (e->key == (v.battle ? SDLK_x : SDLK_e))
		v.right = press;
	else if (e->key == SDLK_r)
		v.up = press;
	else if (e->key == SDLK_f)
		v.down = press;
	else if (e->key == SDLK_t)
		v.reset |= press;
	else if (v.battle && e->key == SDLK_b)
		v.walls ^= press;
	else if (!v.battle && e->key == SDLK_l)
		v.dynamic ^= press;
	else if (!v.battle && e->key == SDLK_k)
		v.weather = (v.weather + press) % 3;
	else
		return 0;
	return 1;
}
int project(void *instance, const OAPoint3 *point, OAPoint2 *screen)
{
	const auto &v = *static_cast<LiveView *>(instance);
	const auto p = v.half + v.camera.project(v.world(*point));
	*screen = {float(p.x), float(p.y)};
	return 1;
}
int unproject(void *instance, const OAPoint2 *screen, OARay *ray)
{
	const auto &v = *static_cast<LiveView *>(instance);
	auto plane = [&](double z)
	{
		auto p = v.camera.plane(OpenApoc::Vec2<double>{screen->x, screen->y} - v.half,
		                        z * v.tileSize().z) /
		             v.tileSize() +
		         v.border();
		return OAPoint3{float(p.x), float(p.y), float(p.z)};
	};
	*ray = {plane(128), plane(-1)};
	return 1;
}
int scroll(void *instance, const OAPoint2 *pixels, OAPoint2 *tiles)
{
	const auto &v = *static_cast<LiveView *>(instance);
	auto d = (v.camera.plane({pixels->x, pixels->y}, v.camera.center.z) - v.camera.center) /
	         v.tileSize();
	*tiles = {float(d.x), float(d.y)};
	return 1;
}
const OAViewHooks hooks{input, project, unproject, scroll};
template <bool battle> void *create(const char *path)
try
{
	auto v = std::make_unique<LiveView>();
	v->battle = battle;
	v->native = battle ? openapoc_battle_renderer_v1()->create(path)
	                   : openapoc_tile_renderer_v2()->create(path);
	return v->native ? v.release() : nullptr;
}
catch (...)
{
	return nullptr;
}
void destroy(void *instance)
{
	std::unique_ptr<LiveView> v(static_cast<LiveView *>(instance));
	if (v->battle)
		openapoc_battle_renderer_v1()->destroy(v->native);
	else
		openapoc_tile_renderer_v2()->destroy(v->native);
}
int cityScene(void *instance, const OASceneFrame *f, OATileImage *out)
try
{
	auto &v = *static_cast<LiveView *>(instance);
	if (!v.enabled)
		return 0;
	v.advance(f->center, f->city.width, f->city.height);
	::OATileImage image{};
	if (!v.draw(*f, image))
		return 0;
	*out = {image.rgba, image.width, image.height, image.revision, 0};
	return 1;
}
catch (...)
{
	return 0;
}
int battleScene(void *instance, const OABattleFrame *f, OATileImage *out)
try
{
	auto &v = *static_cast<LiveView *>(instance);
	if (!v.enabled)
		return 0;
	v.advance(f->center, f->width, f->height);
	::OATileImage image{};
	if (!drawBattle(v, *f, image))
		return 0;
	*out = {image.rgba, image.width, image.height, image.revision, !v.walls};
	return 1;
}
catch (...)
{
	return 0;
}
} // namespace
extern "C" EXPORT const OATileRendererV4 *openapoc_tile_renderer_v4()
{
	static const OATileRendererV4 api{
	    sizeof(OASceneFrame), sizeof(OASceneObject), create<false>, destroy, cityScene, hooks};
	return &api;
}
extern "C" EXPORT const OABattleRendererV3 *openapoc_battle_renderer_v3()
{
	static const OABattleRendererV3 api{
	    sizeof(OABattleFrame), sizeof(OABattleUnit), create<true>, destroy, battleScene, hooks};
	return &api;
}
} // namespace Hooks
