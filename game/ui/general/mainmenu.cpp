#include "game/ui/general/mainmenu.h"
#include "creditsmenu.h"
#include "forms/form.h"
#include "forms/label.h"
#include "forms/ui.h"
#include "framework/configfile.h"
#include "framework/event.h"
#include "framework/framework.h"
#include "framework/jukebox.h"
#ifdef __APPLE__
#include "framework/os/apple_battle.h"
#include "library/strings_format.h"
#include <chrono>
#endif
#include "framework/keycodes.h"
#include "game/state/gamestate.h"
#include "game/ui/debugtools/debugmenu.h"
#include "game/ui/general/difficultymenu.h"
#include "game/ui/general/loadingscreen.h"
#include "game/ui/general/modsscreen.h"
#include "game/ui/general/savemenu.h"
#include "game/ui/skirmish/skirmish.h"
#include "game/ui/tileview/cityview.h"
#include "game/ui/tileview/tour.h"
#include "version.h"
#include <future>

namespace OpenApoc
{
namespace
{

ConfigOptionString demoShot("Game", "Demo", tr("Start the Demo tour at this shot, such as city-1"),
                            "");

std::shared_future<void> loadSkirmishState(sp<GameState> state)
{
	return fw().threadPoolEnqueue(
	    [state]()
	    {
		    state->loadMods();
		    state->startGame();
		    state->initState();
		    state->fillPlayerStartingProperty();
		    state->fillOrgStartingProperty();
	    });
}

} // namespace

MainMenu::MainMenu() : Stage(), mainmenuform(ui().getForm("mainmenu"))
{
	auto versionLabel = mainmenuform->findControlTyped<Label>("VERSION_LABEL");
	versionLabel->setText(OPENAPOC_VERSION);
#ifndef NDEBUG
	auto debugButton = mainmenuform->findControlTyped<Control>("BUTTON_DEBUG");
	debugButton->setVisible(true);
#endif
}

MainMenu::~MainMenu() = default;

void MainMenu::begin()
{
	fw().jukebox->play(JukeBox::PlayList::City);
	if (const auto shot = demoShot.get(); !shot.empty())
		Tour::start(shot);
}

void MainMenu::pause() {}

void MainMenu::resume() {}

void MainMenu::finish() {}

void MainMenu::eventOccurred(Event *e)
{
	mainmenuform->eventOccured(e);

	if (e->type() == EVENT_KEY_DOWN)
	{
		if (e->keyboard().KeyCode == SDLK_ESCAPE)
		{
			fw().stageQueueCommand({StageCmd::Command::QUIT});
			return;
		}
		if (e->keyboard().KeyCode == SDLK_d)
		{
			fw().stageQueueCommand({StageCmd::Command::PUSH, mksp<DebugMenu>()});
			return;
		}
	}

	if (e->type() == EVENT_FORM_INTERACTION && e->forms().EventFlag == FormEventType::ButtonClick)
	{
		/* Options menu commented out until useful
		* if (e->forms().RaisedBy->Name == "BUTTON_OPTIONS")
		*{
		*	fw().stageQueueCommand({StageCmd::Command::PUSH, mksp<OptionsMenu>()});
		*	return;
		} */
		if (e->forms().RaisedBy->Name == "BUTTON_MODS")
		{
			fw().stageQueueCommand({StageCmd::Command::PUSH, mksp<ModsScreen>()});
			return;
		}
		if (e->forms().RaisedBy->Name == "BUTTON_CREDITS")
		{
			fw().stageQueueCommand({StageCmd::Command::PUSH, mksp<CreditsMenu>()});
			return;
		}
		if (e->forms().RaisedBy->Name == "BUTTON_QUIT")
		{
			fw().stageQueueCommand({StageCmd::Command::QUIT});
			return;
		}
		if (e->forms().RaisedBy->Name == "BUTTON_NEWGAME")
		{
			fw().stageQueueCommand({StageCmd::Command::PUSH, mksp<DifficultyMenu>()});
			return;
		}
		if (e->forms().RaisedBy->Name == "BUTTON_SKIRMISH")
		{
			auto loadedState = mksp<GameState>();
			loadedState->difficulty = 0;
			loadedState->skirmishFromMainMenu = true;
			fw().stageQueueCommand(
			    {StageCmd::Command::PUSH,
			     mksp<LoadingScreen>(nullptr, loadSkirmishState(loadedState),
			                         [loadedState]() { return mksp<Skirmish>(loadedState); })});
			return;
		}
		if (e->forms().RaisedBy->Name == "BUTTON_DEMO")
		{
			Tour::start();
			return;
		}
		if (e->forms().RaisedBy->Name == "BUTTON_DEBUG")
		{
			fw().stageQueueCommand({StageCmd::Command::PUSH, mksp<DebugMenu>()});
			return;
		}
		if (e->forms().RaisedBy->Name == "BUTTON_LOADGAME")
		{
			fw().stageQueueCommand(
			    {StageCmd::Command::PUSH, mksp<SaveMenu>(SaveMenuAction::LoadNewGame, nullptr)});
			return;
		}
	}
}

void MainMenu::update()
{
#ifdef __APPLE__
	const auto progress = battleProgress.load();
	auto panel = mainmenuform->findControl("BATTLE_PREPARATION");
	panel->setVisible(progress.phase != BattlePreparation::Idle);
	if (panel->isVisible())
	{
		const auto percent = progress.percent();
		UString status;
		switch (progress.phase)
		{
			case BattlePreparation::Reading:
				status = tr("Reading battle maps from disc");
				break;
			case BattlePreparation::Textures:
				status = format(tr("Preparing textures {0} of {1}  ({2}%)"), progress.completed,
				                progress.total, percent);
				break;
			case BattlePreparation::Maps:
				status = format(tr("Building 3D battle set {0} of {1}  ({2}%)"),
				                progress.completed + 1, progress.total, percent);
				break;
			case BattlePreparation::Ready:
				status = tr("3D battles ready");
				break;
			case BattlePreparation::Failed:
				status = tr("3D battles unavailable. Check disc and free space.");
				break;
			case BattlePreparation::Idle:
				break;
		}
		// Some sets take a minute. Keep activity visible between completed sets.
		if (progress.phase == BattlePreparation::Reading ||
		    progress.phase == BattlePreparation::Maps)
		{
			using namespace std::chrono;
			const auto ms = duration_cast<milliseconds>(steady_clock::now().time_since_epoch());
			status += UString(1 + ms.count() / 500 % 3, '.');
		}
		auto label = panel->findControlTyped<Label>("BATTLE_STATUS");
		if (label->getText() != status)
			label->setText(status);
		auto track = panel->findControl("BATTLE_TRACK");
		track->setVisible(progress.phase != BattlePreparation::Failed);
		auto fill = track->findControl("BATTLE_FILL");
		fill->setVisible(percent > 0);
		const int width = track->Size.x * percent / 100;
		if (width && width != fill->Size.x)
		{
			fill->Size.x = width;
			fill->setDirty();
		}
	}
#endif
	mainmenuform->update();
}

void MainMenu::render() { mainmenuform->render(); }

bool MainMenu::isTransition() { return false; }
}; // namespace OpenApoc
