#include "framework/configfile.h"
#include "framework/options.h"
#include "game/ui/tileview/battleplugin.h"
#include "game/ui/tileview/tileplugin.h"
#include <iostream>

using namespace OpenApoc;

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;
	if (TilePlugin::load())
	{
		std::cerr << "Enabling a mod alone must not load native code\n";
		return EXIT_FAILURE;
	}
	config().set("Game.TileRenderer", UString("fixture"));
	auto city = TilePlugin::load();
	if (!city || BattlePlugin::load())
	{
		std::cerr << "Expected a compatible city entry and an incompatible battle entry\n";
		return EXIT_FAILURE;
	}
	const auto view = city->view();
	if (!view.input({OA_KEY_DOWN, 'j'}) || view.input({OA_KEY_UP, 'j'}) ||
	    view.input({OA_KEY_DOWN, 'k'}))
	{
		std::cerr << "The module must choose which keys to consume\n";
		return EXIT_FAILURE;
	}
	Options::modList.set("base:fixture2");
	if (TilePlugin::load())
		return EXIT_FAILURE;
	Options::modList.set("base:../mods/fixture");
	config().set("Game.TileRenderer", UString("../mods/fixture"));
	if (TilePlugin::load())
		return EXIT_FAILURE;

	if (view.project({4, 5, 4}) != Vec2<float>{370, 215} ||
	    view.project({4, 9, 4}) != Vec2<float>{345, 227.5f} || view.project({4, 0, 4}).x >= 0 ||
	    view.scroll({30, 20}) != Vec3<float>{3, -2, 0})
		return EXIT_FAILURE;
	const Vec3<float> low{0, 0, 0}, high{10, 9, 8};
	const auto up = view.ray({370, 215}, low, high);
	const auto horizontal = view.ray({320, 240}, low, high);
	if (!up || up->start != Vec3<float>{2, 1, 3} || up->end != Vec3<float>{6, 9, 5} ||
	    !horizontal || horizontal->end != Vec3<float>{2, 9, 3} ||
	    view.ray({320, 240}, {0, 0, 4}, high) || view.ray({-1, 240}, low, high))
		return EXIT_FAILURE;
	return EXIT_SUCCESS;
}
