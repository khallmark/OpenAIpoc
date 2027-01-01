#pragma once

#include "framework/stage.h"
#include "game/state/scripts.h"
#include "library/sp.h"
#include <functional>

namespace OpenApoc
{

class Form;
class GameState;

// A list of choices from the script of a mod
class ScriptMenu : public Stage
{
  private:
	sp<Form> form;
	sp<GameState> state;
	Scripts::Menu menu;
	// What the game does when the player picks a choice that the script leaves to the game
	std::function<void()> otherwise;
	// Choices that do not fit are on further pages
	size_t first = 0;

	void showPage();
	void choose(size_t index);

  public:
	ScriptMenu(sp<GameState> state, Scripts::Menu menu, std::function<void()> otherwise);
	~ScriptMenu() override;
	// Stage control
	void begin() override;
	void pause() override;
	void resume() override;
	void finish() override;
	void eventOccurred(Event *e) override;
	void update() override;
	void render() override;
	bool isTransition() override;
};

// Shows the menu or starts the battle that a script has asked for since the last call, if any
void answerScripts(sp<GameState> state, std::function<void()> otherwise = {});

} // namespace OpenApoc
