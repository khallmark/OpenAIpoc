#pragma once

namespace OpenApoc
{
// Allow two fresh contexts after a failed frame. A good frame restores the budget.
class SceneRetry
{
	int failures = 0;

  public:
	bool again() { return ++failures <= 2; }
	void success() { failures = 0; }
};
} // namespace OpenApoc
