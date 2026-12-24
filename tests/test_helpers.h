#pragma once

#include "framework/configfile.h"
#include "framework/logger.h"
#include "library/strings.h"
#include <cstdlib>
#include <utility>
#include <vector>

namespace OpenApoc
{
namespace TestHelpers
{

#define TEST_REQUIRE(cond, ...)                                                                    \
	do                                                                                             \
	{                                                                                              \
		if (!(cond))                                                                               \
		{                                                                                          \
			LogError(__VA_ARGS__);                                                                 \
			return false;                                                                          \
		}                                                                                          \
	} while (0)

inline int runTestSuite(const std::vector<std::pair<const char *, bool (*)()>> &tests)
{
	bool anyFailed = false;
	for (const auto &t : tests)
	{
		LogInfo("Running {0}", t.first);
		if (!t.second())
		{
			LogError("FAILED {0}", t.first);
			anyFailed = true;
		}
		else
		{
			LogInfo("PASSED {0}", t.first);
		}
	}
	return anyFailed ? EXIT_FAILURE : EXIT_SUCCESS;
}

} // namespace TestHelpers
} // namespace OpenApoc
