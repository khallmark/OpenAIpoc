#ifndef _USE_MATH_DEFINES
#define _USE_MATH_DEFINES
#endif
#include "game/ui/general/loadingscreen.h"
#include "framework/configfile.h"
#include "framework/data.h"
#include "framework/event.h"
#include "framework/framework.h"
#include "framework/image.h"
#include "framework/options.h"
#include "framework/renderer.h"
#include "framework/uianimation.h"
#include "game/state/gameevent.h"
#include "game/state/gamestate.h"
#include "game/state/rules/battle/battlecommonimagelist.h"
#include "game/ui/general/messagebox.h"
#include "game/ui/tileview/battleview.h"
#include <algorithm>

namespace OpenApoc
{

LoadingScreen::LoadingScreen(sp<GameState> state, std::shared_future<void> task,
                             std::function<sp<Stage>()> nextScreenFn, sp<Image> background,
                             int scaleDivisor, bool showRotatingImage)
    : Stage(), loadingTask(std::move(task)), nextScreenFn(std::move(nextScreenFn)),
      backgroundimage(background), showRotatingImage(showRotatingImage), scaleDivisor(scaleDivisor),
      state(state)
{
}

void LoadingScreen::begin()
{
	// FIXME: This is now useless, as it doesn't actually load anything interesting here
	if (showRotatingImage)
	{
		loadingimage = fw().data->loadImage("ui/loading.png");
	}
	if (!backgroundimage)
	{
		backgroundimage = fw().data->loadImage("ui/logo.png");
	}
	auto poster = std::dynamic_pointer_cast<RGBImage>(backgroundimage);
	fw().displaySetIcon(poster);
	if (state && state->battle_common_image_list && poster &&
	    poster == state->battle_common_image_list->loadingImage &&
	    Options::optionUiAnimations.get())
	{
		auto bay = std::dynamic_pointer_cast<RGBImage>(fw().data->loadImage("ui/briefing/bay.png"));
		auto foreground = fw().data->loadImage("ui/briefing/equipment.png");
		if (bay && foreground && bay->size == foreground->size &&
		    poster->size == Vec2<unsigned int>{640, 480})
		{
			// Transparent bay pixels store ENTTACT.PCX coordinates, not poster artwork.
			// Composite into a private image so the cached mapping survives repeat visits.
			auto wall = mksp<RGBImage>(bay->size);
			RGBImageLock source(poster, ImageLockUse::Read);
			RGBImageLock mapping(bay, ImageLockUse::Read);
			RGBImageLock output(wall);
			for (unsigned y = 0; y < bay->size.y; y++)
			{
				for (unsigned x = 0; x < bay->size.x; x++)
				{
					auto pixel = mapping.get({x, y});
					if (pixel.a == 0)
					{
						unsigned u = pixel.r + (pixel.b & 1) * 256;
						unsigned v = pixel.g + (pixel.b >> 1) * 256;
						if (u < poster->size.x && v < poster->size.y)
							pixel = source.get({u, v});
					}
					output.set({x, y}, pixel);
				}
			}
			backgroundimage = wall;
			equipment = foreground;
			shotProgress = 0.0f;
		}
	}
	loadingimageangle = 0;
	if (Options::asyncLoading.get() == false)
	{
		loadingTask.wait();
	}
	shotStart = std::chrono::steady_clock::now();
}

void LoadingScreen::pause() {}

void LoadingScreen::resume() {}

void LoadingScreen::finish() {}

void LoadingScreen::eventOccurred(Event *e)
{
	if (e->type() == EVENT_KEY_DOWN || e->type() == EVENT_MOUSE_DOWN ||
	    e->type() == EVENT_FINGER_DOWN || e->type() == EVENT_JOYSTICK_BUTTON_DOWN)
		shotProgress = 1.0f;
	if (!state)
	{
		return;
	}
	if (e->type() == EVENT_GAME_STATE)
	{
		auto gameEvent = dynamic_cast<GameEvent *>(e);
		if (!gameEvent)
		{
			LogError("Invalid game state event");
			return;
		}
		if (!gameEvent->message().empty())
		{
			state->logEvent(gameEvent);
		}
		switch (gameEvent->type)
		{
			default:
				break;
		}
	}
}

void LoadingScreen::update()
{
	if (shotProgress < 1.0f)
	{
		std::chrono::duration<float, std::milli> elapsed =
		    std::chrono::steady_clock::now() - shotStart;
		shotProgress = uiAnimationProgress(elapsed.count(), 2600.0f);
		if (shotProgress < 1.0f)
			return;
	}
	loadingimageangle += (float)(M_PI + 0.05f);
	if (loadingimageangle >= (float)(M_PI * 2.0f))
		loadingimageangle -= (float)(M_PI * 2.0f);

	auto status = this->loadingTask.wait_for(std::chrono::seconds(0));
	if (Options::asyncLoading.get() == false)
	{
		LogAssert(status == std::future_status::ready);
	}
	switch (status)
	{
		case std::future_status::ready:
		{
			fw().stageQueueCommand({StageCmd::Command::REPLACE, nextScreenFn()});
			showProblems();
			return;
		}
		default:
			// Not yet finished
			return;
	}
}

void LoadingScreen::render()
{
	int logow = fw().displayGetWidth() / scaleDivisor;
	int logoh = fw().displayGetHeight() / scaleDivisor;
	float logoscw = logow / static_cast<float>(backgroundimage->size.x);
	float logosch = logoh / static_cast<float>(backgroundimage->size.y);
	float logosc = std::min(logoscw, logosch);

	Vec2<float> logoPosition{fw().displayGetWidth() / 2 - (backgroundimage->size.x * logosc / 2),
	                         fw().displayGetHeight() / 2 - (backgroundimage->size.y * logosc / 2)};
	Vec2<float> logoSize{backgroundimage->size.x * logosc, backgroundimage->size.y * logosc};

	if (equipment)
	{
		// Push toward the poster. Nearby equipment crosses the frame faster than the wall.
		float scale = std::min(std::max(logoscw, logosch), 1.33f * logosc);
		Vec2<float> frame = Vec2<float>(backgroundimage->size) * scale;
		Vec2<float> centre{logow * 0.5f, logoh * 0.5f};
		Vec2<float> wallSize = frame * (1.0f + 0.12f * shotProgress);
		Vec2<float> nearSize = frame * (1.0f + 0.24f * shotProgress);
		fw().renderer->drawScaled(backgroundimage,
		                          centre - wallSize * 0.5f +
		                              Vec2<float>{-0.035f, 0.02f} * frame.x * shotProgress,
		                          wallSize);
		fw().renderer->drawScaled(equipment,
		                          centre - nearSize * 0.5f +
		                              Vec2<float>{-0.105f, 0.03f} * frame.x * shotProgress,
		                          nearSize);
		if (shotProgress < 1.0f)
			return;
	}
	else
		fw().renderer->drawScaled(backgroundimage, logoPosition, logoSize);
	if (loadingimage)
	{
		fw().renderer->drawRotated(
		    loadingimage, Vec2<float>{24, 24},
		    Vec2<float>{fw().displayGetWidth() - 50, fw().displayGetHeight() - 50},
		    loadingimageangle);
	}
}

bool LoadingScreen::isTransition() { return false; }

}; // namespace OpenApoc
