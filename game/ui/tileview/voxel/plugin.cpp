#include "game/ui/tileview/citygl.h"
#include "game/ui/tileview/cityinput.h"
#include <algorithm>
#include <cstring>
#include <future>
#include <iostream>

namespace
{
using namespace OpenApoc;
using namespace std::chrono_literals;

struct Frame
{
	Vec2<int> size, origin;
	std::vector<Colour> pixels, palette;
	bool dusk;
};

struct View
{
	CityMesh mesh;
#ifdef CITY_GLES
	up<CityGL> gpu = mkup<CityGL>();
#endif
	std::vector<int> requested;
	Frame current{};
	uint64_t revision = 0;
	bool failed = false;
	// Only the worker touches the mesh and GL state after initialization. Join it
	// before destroying either, and before the host unloads the module.
	std::future<Frame> pending;

	Frame paint(Frame frame, bool rebuild)
	{
		if (rebuild)
		{
			mesh.layout = requested;
			mesh.build();
#ifdef CITY_GLES
			gpu = mkup<CityGL>();
#endif
		}
		// At 45/30 degrees one voxel projects to (+1,+.5), (-1,+.5) or
		// (0,-1). Invert the integer offset used for picking, including odd sizes.
		CityCamera camera;
		camera.scale = std::sqrt(2.);
		auto d = Vec2<double>(frame.size) * .5 - Vec2<double>(frame.origin);
		camera.center = {d.y + d.x * .5, d.y - d.x * .5, 0};
		frame.pixels.resize(size_t(frame.size.x) * frame.size.y);
		constexpr auto style = CityMesh::Style::Upscaled;
#ifdef CITY_GLES
		if (gpu)
		{
			if (gpu->render(mesh, camera, frame.size, frame.palette, frame.pixels.data(),
			                {style, true, frame.dusk}))
				return frame;
			gpu.reset();
			std::cerr << "Voxel city: EGL unavailable, using software\n";
		}
#endif
		mesh.render(camera, frame.size, frame.palette, frame.pixels.data(),
		            {style, true, frame.dusk, false, true});
		return frame;
	}

	bool draw(const OACityFrame &input, OATileImage &image)
	{
		if (failed)
			return false;
		if (pending.valid() && pending.wait_for(0ms) == std::future_status::ready)
		{
			current = pending.get();
			++revision;
		}
		const Vec2<int> size{input.width, input.height}, origin{input.originX, input.originY};
		constexpr int margin = 192;
		auto offset = origin - current.origin;
		bool changed =
		    requested.empty() || !std::equal(requested.begin(), requested.end(), input.layout);
		bool covered = !changed && !current.pixels.empty() && offset.x <= 0 && offset.y <= 0 &&
		               offset.x + current.size.x >= size.x && offset.y + current.size.y >= size.y;
		// The last four palette entries pulse every tick for UI indicators.
		if (!pending.valid() &&
		    (!covered || current.size != size + 2 * margin ||
		     std::abs(offset.x + margin) > margin / 2 || std::abs(offset.y + margin) > margin / 2 ||
		     current.dusk != bool(input.dusk) ||
		     std::memcmp(input.palette, current.palette.data(), 252 * 4)))
		{
			if (requested.empty())
				loadCityTiles(mesh, input.tiles, input.lots, input.lotCount);
			if (changed)
			{
				requested.assign(input.layout, input.layout + 100000);
				current = {};
			}
			Frame next{
			    size + 2 * margin, origin + margin, {}, std::vector<Colour>(256), bool(input.dusk)};
			std::memcpy(next.palette.data(), input.palette, 256 * 4);
			pending = std::async(std::launch::async, &View::paint, this, std::move(next), changed);
		}
		if (!covered)
			return false;
		image = {reinterpret_cast<const uint8_t *>(current.pixels.data()),
		         current.size.x,
		         current.size.y,
		         offset.x,
		         offset.y,
		         revision};
		return true;
	}
};

void *create(const char *)
{
	try
	{
		return new View;
	}
	catch (...)
	{
		return nullptr;
	}
}
void destroy(void *instance) { delete static_cast<View *>(instance); }
int city(void *instance, const OACityFrame *frame, OATileImage *image)
{
	auto &view = *static_cast<View *>(instance);
	try
	{
		return view.draw(*frame, *image);
	}
	catch (const std::exception &e)
	{
		std::cerr << "Voxel city: " << e.what() << '\n';
		view.failed = true;
		return 0;
	}
}
} // namespace

#ifdef _WIN32
#define OA_EXPORT __declspec(dllexport)
#else
#define OA_EXPORT __attribute__((visibility("default")))
#endif
extern "C" OA_EXPORT const OATileRendererV1 *openapoc_tile_renderer_v1()
{
	static const OATileRendererV1 api{create, destroy, city, nullptr};
	return &api;
}
