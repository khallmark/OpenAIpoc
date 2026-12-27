#include "game/ui/tileview/maprenderer.h"
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <limits>

using namespace OpenApoc;

namespace
{
int problems = 0;
void check(bool ok, const char *what)
{
	if (!ok)
	{
		std::cerr << "FAILED: " << what << '\n';
		problems++;
	}
}
bool near(Vec2<float> a, float x, float y)
{
	return std::abs(a.x - x) < .01f && std::abs(a.y - y) < .01f;
}

// A module whose next answer the test decides.
int live = 0, renders = 0, status = OA_MAP_DRAWN;
bool rayAnswers = true;
float rayEnd = 0;
void (*spoil)(OAMapImage &) = nullptr;
uint8_t pixels[3 * 2 * 4];

void *create(const char *, char *, uint32_t) { return ++live, &live; }
void *refuse(const char *, char *error, uint32_t size)
{
	std::memset(error, 'x', size); // no final zero
	return nullptr;
}
void destroy(void *) { --live; }
int render(void *, const OAMapFrame *frame, OAMapImage *image, char *error, uint32_t)
{
	renders++;
	*image = {frame->id, {pixels, frame->width, frame->height}, sizeof(pixels)};
	if (spoil)
		spoil(*image);
	if (status == OA_MAP_FAILED)
		std::strcpy(error, "no models");
	return status;
}
int project(void *, uint64_t, const float *, float *to) { return to[0] = 1, to[1] = 2, 1; }
int ray(void *, uint64_t, const float *, float *from, float *to)
{
	from[2] = 1;
	to[2] = rayEnd;
	return rayAnswers;
}
int scroll(void *, uint64_t, const float *, float *) { return 1; }

const OAMapRendererV1 good{sizeof(OAMapRendererV1),
                           OA_MAP_SCENE_SIZE,
                           create,
                           destroy,
                           render,
                           project,
                           ray,
                           scroll,
                           nullptr};

OAMapFrame frame()
{
	OAMapFrame f{};
	f.width = 3;
	f.height = 2;
	return f;
}

void refused(OAMapRendererV1 table, const char *what)
{
	MapRenderer r;
	r.start(&table, "");
	check(!r.problem().empty() && !r.render(frame()) && !r.shown(), what);
}

void rejected(void (*how)(OAMapImage &), const char *what)
{
	MapRenderer r;
	r.start(&good, "");
	check(r.render(frame()) && r.shown(), "a good image is shown");
	spoil = how;
	check(!r.render(frame()) && !r.shown() && !r.problem().empty(), what);
	spoil = nullptr;
	const auto before = renders;
	check(!r.render(frame()) && renders == before, "a failed module is not asked again");
}
} // namespace

int main(int argc, char **argv)
{
	if (argc != 2)
		return EXIT_FAILURE;

	check(!MapRenderer::load(""), "nothing selected loads nothing");
	check(!MapRenderer::load("relative")->problem().empty(), "relative path");
	check(!MapRenderer::load(UString(argv[1]) + ".missing")->problem().empty(), "missing file");

	auto table = good;
	table.size--;
	refused(table, "wrong table size");
	table = good;
	table.sceneSize++;
	refused(table, "wrong scene size");
	table = good;
	table.ray = nullptr;
	refused(table, "missing callback");
	table = good;
	table.create = refuse;
	refused(table, "failed start with an unterminated reason");
	{
		MapRenderer r;
		r.start(nullptr, "");
		check(!r.problem().empty(), "missing export");
	}

	rejected([](OAMapImage &i) { i.frameId--; }, "stale image");
	rejected([](OAMapImage &i) { i.pixels.width--; }, "wrong width");
	rejected([](OAMapImage &i) { std::swap(i.pixels.width, i.pixels.height); }, "swapped size");
	rejected([](OAMapImage &i) { i.pixels.rgba = nullptr; }, "no pixels");
	rejected([](OAMapImage &i) { i.byteCount--; }, "short buffer");

	{
		MapRenderer r;
		r.start(&good, "");
		check(!r.project({0, 0, 0}) && !r.ray({0, 0}) && !r.scroll({1, 1}), "no image, no camera");
		status = OA_MAP_PREPARING;
		check(!r.render(frame()) && r.problem().empty(), "preparing is no problem");
		status = OA_MAP_DRAWN;
		check(r.render(frame()) && r.project({0, 0, 0}), "ready after preparing");
		status = OA_MAP_UNSUPPORTED;
		check(!r.render(frame()) && r.problem().empty() && !r.project({0, 0, 0}),
		      "declining drops the old camera");
		status = OA_MAP_DRAWN;
		check(r.render(frame()) && r.ray({0, 0}), "drawn again");
		rayEnd = 1;
		check(!r.ray({0, 0}), "a ray without length");
		rayEnd = std::numeric_limits<float>::quiet_NaN();
		check(!r.ray({0, 0}), "a ray that is not finite");
		rayEnd = 0;
		rayAnswers = false;
		check(!r.ray({0, 0}), "a ray that misses");
		rayAnswers = true;
		check(!r.input({}), "input is optional");
		r.hide();
		check(!r.ray({0, 0}), "a hidden image has no camera");
	}
	{
		table = good;
		table.input = [](void *, const OAInput *event)
		{
			check(event->kind == OA_KEY_DOWN, "a failed module receives no key release");
			return 1;
		};
		MapRenderer r;
		r.start(&table, "");
		check(r.input({OA_KEY_DOWN, 'q', 0, 0, 0, 0}), "the module takes a held key");
		status = OA_MAP_FAILED;
		check(!r.render(frame()) && r.problem() == "no models", "the module's own reason");
		r.releaseKeys();
		check(!r.input({}), "Classic keeps input after focus loss");
		status = OA_MAP_DRAWN;
	}
	check(live == 0, "every instance is destroyed");

	// The example module, against positions worked out by hand: one tile east is (20, 6) pixels,
	// south (-8, 14) and up (0, -10), around (50, 20, 2) in the middle of 200 x 100.
	auto plan = MapRenderer::load(argv[1]);
	check(plan && plan->problem().empty(), "the example loads");
	OAMapFrame f{};
	f.view = {OA_CITY, {50, 20, 2}};
	f.width = 200;
	f.height = 100;
	f.mapSize[0] = 140;
	f.mapSize[1] = 120;
	f.mapSize[2] = 12;
	check(plan->render(f), "the example draws");
	const auto at = plan->project({52, 21, 5});
	check(at && near(*at, 132, 46), "project");
	const auto line = plan->ray({132, 46});
	check(line && line->first.z == 12 && line->second.z == 0, "the ray enters from above");
	if (line)
	{
		const auto hit = line->first + (line->second - line->first) * (7 / 12.f); // at z = 5
		check(near({hit.x, hit.y}, 52, 21), "the ray returns to the projected point");
	}
	const auto moved = plan->scroll({12, 20}); // one east and one south
	check(moved && near(*moved, 1, 1), "scroll");

	OAInput zoom{};
	zoom.kind = OA_KEY_DOWN;
	zoom.code = 0x40000057; // keypad +
	check(plan->input(zoom), "the example takes its key");
	const auto still = plan->project({52, 21, 5});
	check(still && near(*still, 132, 46), "a key does not move the image on screen");
	plan->render(f);
	const auto zoomed = plan->project({52, 21, 5});
	check(zoomed && near(*zoomed, 140, 45), "the next image is zoomed");

	const OAMapShot shot{{30, 60, 4}, 0, 0, 0, {5, 5}};
	f.shot = &shot;
	plan->render(f);
	const auto asked = plan->project({31, 60, 4});
	check(asked && near(*asked, 100 + 20 * 100 / 70.f, 50 + 6 * 100 / 70.f), "the game's own shot");
	f.shot = nullptr;
	plan->render(f);
	const auto back = plan->project({52, 21, 5});
	check(back && near(*back, 140, 45), "the player's camera returns");

	auto toggle = zoom;
	toggle.code = 0x40000055;
	plan->input(toggle);
	check(!plan->render(f) && plan->problem().empty(), "the example gives way to Classic");
	check(plan->input(toggle) && plan->render(f), "its key works while Classic is on screen");
	return problems ? EXIT_FAILURE : EXIT_SUCCESS;
}
