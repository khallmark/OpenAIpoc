#pragma once

namespace OpenApoc
{
bool iosIsPad();
// The orientations to give SDL, in SDL_HINT_ORIENTATIONS form.
const char *iosOrientations();
void attachIosGameWindow();
// Give the game's view the shape of its window. SDL turns the view on its side when it thinks the
// iPad is held the other way, and iPadOS 26 and later no longer give it a dependable answer.
void fitIosGameView();
} // namespace OpenApoc
