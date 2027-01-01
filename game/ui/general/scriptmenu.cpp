#include "game/ui/general/scriptmenu.h"
#include "forms/form.h"
#include "forms/label.h"
#include "forms/textbutton.h"
#include "forms/ui.h"
#include "framework/event.h"
#include "framework/font.h"
#include "framework/framework.h"
#include "framework/keycodes.h"
#include "framework/renderer.h"
#include "game/state/battle/battle.h"
#include "game/state/gamestate.h"
#include "game/ui/general/loadingscreen.h"
#include "game/ui/tileview/battleview.h"
#include "game/ui/tileview/cityview.h"
#include "library/strings_format.h"
#include <algorithm>

namespace OpenApoc
{

namespace
{
constexpr int MARGIN = 8;
constexpr Vec2<int> BUTTON_SIZE = {344, 22};
constexpr size_t CHOICES_PER_PAGE = 12;
} // namespace

ScriptMenu::ScriptMenu(sp<GameState> state, Scripts::Menu menu, std::function<void()> otherwise)
    : Stage(), state(state), menu(std::move(menu)), otherwise(std::move(otherwise))
{
	showPage();
}

ScriptMenu::~ScriptMenu() = default;

void ScriptMenu::showPage()
{
	form = mksp<Form>();
	form->BackgroundColour = {148, 148, 148, 255};
	form->Size.x = BUTTON_SIZE.x + 2 * MARGIN;
	int y = MARGIN;
	const auto font = ui().getFont("smalfont");
	for (const auto &text : {to_upper(menu.title), menu.text})
	{
		if (text.empty())
		{
			continue;
		}
		auto label = form->createChild<Label>(text, font);
		label->Size = {BUTTON_SIZE.x, font->getFontHeight(text, BUTTON_SIZE.x)};
		label->Location = {MARGIN, y};
		label->TextHAlign = HorizontalAlignment::Centre;
		y += label->Size.y + MARGIN;
	}
	const auto addButton = [&](const UString &text, const UString &name)
	{
		auto button = form->createChild<TextButton>(text, ui().getFont("smallset"));
		button->Name = name;
		button->Size = BUTTON_SIZE;
		button->RenderStyle = TextButton::ButtonRenderStyle::Bevel;
		button->Location = {MARGIN, y};
		y += BUTTON_SIZE.y + 2;
	};
	const size_t last = std::min(menu.choices.size(), first + CHOICES_PER_PAGE);
	for (size_t i = first; i < last; i++)
	{
		addButton(menu.choices[i], format("CHOICE_{0}", i));
	}
	if (menu.choices.size() > CHOICES_PER_PAGE)
	{
		addButton(tr("More"), "MORE");
	}
	form->Size.y = y + MARGIN;
	form->align(HorizontalAlignment::Centre, VerticalAlignment::Centre);
}

void ScriptMenu::choose(size_t index)
{
	fw().stageQueueCommand({StageCmd::Command::POP});
	if (!state->scripts->choose(menu, index))
	{
		if (otherwise)
		{
			otherwise();
		}
		return;
	}
	answerScripts(state, otherwise);
}

void ScriptMenu::begin() {}

void ScriptMenu::pause() {}

void ScriptMenu::resume() {}

void ScriptMenu::finish() {}

void ScriptMenu::eventOccurred(Event *e)
{
	// The form may be replaced while it handles this event
	const auto current = form;
	current->eventOccured(e);
	if (e->type() == EVENT_KEY_DOWN)
	{
		const auto key = e->keyboard().KeyCode;
		if (key == SDLK_ESCAPE)
		{
			fw().stageQueueCommand({StageCmd::Command::POP});
		}
		else if ((key == SDLK_RETURN || key == SDLK_KP_ENTER) && menu.choices.size() == 1)
		{
			choose(0);
		}
		return;
	}
	if (e->type() != EVENT_FORM_INTERACTION || e->forms().EventFlag != FormEventType::ButtonClick)
	{
		return;
	}
	const auto &name = e->forms().RaisedBy->Name;
	if (name == "MORE")
	{
		first = first + CHOICES_PER_PAGE < menu.choices.size() ? first + CHOICES_PER_PAGE : 0;
		showPage();
		return;
	}
	for (size_t i = 0; i < menu.choices.size(); i++)
	{
		if (name == format("CHOICE_{0}", i))
		{
			choose(i);
			return;
		}
	}
}

void ScriptMenu::update() { form->update(); }

void ScriptMenu::render()
{
	fw().stageGetPrevious(this->shared_from_this())->render();
	form->render();
	fw().renderer->drawRect(form->Location, form->Size, Colour{48, 48, 52, 255});
	fw().renderer->drawRect(form->Location + 2, form->Size - 2, Colour{96, 100, 104, 255});
	fw().renderer->drawRect(form->Location + 1, form->Size - 2, Colour{236, 236, 236, 255});
}

bool ScriptMenu::isTransition() { return false; }

void answerScripts(sp<GameState> state, std::function<void()> otherwise)
{
	if (!state->scripts)
	{
		return;
	}
	if (auto menu = state->scripts->takeMenu())
	{
		fw().stageQueueCommand(
		    {StageCmd::Command::PUSH, mksp<ScriptMenu>(state, *menu, std::move(otherwise))});
	}
	else if (auto match = state->scripts->takeBattle())
	{
		auto task = fw().threadPoolEnqueue(
		    [state, match = *match]() -> void
		    {
			    Battle::stageBattle(*state, match);
			    if (state->current_battle)
			    {
				    Battle::enterBattle(*state);
			    }
		    });
		fw().stageQueueCommand({StageCmd::Command::REPLACEALL,
		                        mksp<LoadingScreen>(state, std::move(task),
		                                            [state]() -> sp<Stage>
		                                            {
			                                            if (state->current_battle)
			                                            {
				                                            return mksp<BattleView>(state);
			                                            }
			                                            return mksp<CityView>(state);
		                                            })});
	}
}

} // namespace OpenApoc
