#pragma once

#include <algorithm>
#include <glm/common.hpp>
#include <glm/vec3.hpp>

namespace OpenApoc
{
// Visit every tile crossed, even when the line only clips a corner. The start is in sight.
template <typename Seen> bool clearShot(glm::vec3 from, glm::vec3 to, Seen seen)
{
	glm::ivec3 tile(glm::floor(from)), end(glm::floor(to));
	const glm::dvec3 delta = glm::dvec3(to) - glm::dvec3(from);
	while (tile != end)
	{
		glm::dvec3 next{2};
		for (int i = 0; i < 3; i++)
			if (tile[i] != end[i])
				next[i] = (tile[i] + (delta[i] > 0) - double(from[i])) / delta[i];
		// At an exact edge or corner, cross the tied planes together.
		const double first = std::min({next.x, next.y, next.z});
		for (int i = 0; i < 3; i++)
			if (next[i] == first)
				tile[i] += delta[i] > 0 ? 1 : -1;
		if (!seen(glm::vec3(tile)))
			return false;
	}
	return true;
}
} // namespace OpenApoc
