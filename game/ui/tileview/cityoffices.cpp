#include "game/ui/tileview/citymesh.h"

namespace OpenApoc::City3D
{
void Builder::office(Model &m, int t)
{
	// Allocate the padded sheet only for roofs. Other painted faces use the tile directly.
	const auto name = "office-" + std::to_string(t);
	if (t == 144 || t == 145 || t == 160 || t == 896 || t == 897 || t == 899 || t == 900)
		m = *authored(name, {{"sheet", stack({t})}});
	else
		m = *authored(name, {{"tile", [t](double u, double v) { return tileUV(t, u, v); }}});
}
} // namespace OpenApoc::City3D
