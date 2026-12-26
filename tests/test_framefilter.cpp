#include "framework/event.h"
#include "framework/framefilter.h"
#include "framework/image.h"
#include <cstdlib>

using namespace OpenApoc;

int main(int argc, char **argv)
{
	if (argc != 2 || FrameFilter::load("") || FrameFilter::load("relative-path"))
		return EXIT_FAILURE;
	auto filter = FrameFilter::load(argv[1]);
	if (!filter)
		return EXIT_FAILURE;

	// Adjacent scanlines should differ, even on flat grey. Use an odd, non-square image.
	const Colour grey{128, 128, 128};
	auto image = mksp<RGBImage>(Vec2<unsigned>{7, 5}, grey);
	RGBImageLock pixels(image, ImageLockUse::Read);
	const auto *output = filter->process(image, {}, {7, 5});
	const auto stride = 4 * image->size.x;
	if (!output || output[stride] >= output[2 * stride])
		return EXIT_FAILURE;
	// The filter lends its result separately. The readback must still contain Classic.
	if (pixels.get({0, 1}) != grey || pixels.get({0, 2}) != grey)
		return EXIT_FAILURE;

	// A key release affects only one input batch. Bypass must preserve every input byte.
	KeyboardEvent toggle(EVENT_KEY_UP);
	toggle.keyboard().KeyCode = '`';
	filter->observe(toggle);
	auto original = mksp<RGBImage>(Vec2<unsigned>{3, 1}, grey);
	if (filter->process(original, {}, {3, 1}) || filter->process(original, {}, {3, 1}))
		return EXIT_FAILURE;
	RGBImageLock unchanged(original, ImageLockUse::Read);
	for (unsigned x = 0; x < 3; x++)
		if (unchanged.get({x, 0}) != grey)
			return EXIT_FAILURE;
	filter->observe(toggle);
	return filter->process(original, {}, {3, 1}) ? EXIT_SUCCESS : EXIT_FAILURE;
}
