#include "game/ui/tileview/citymesh.h"

namespace OpenApoc::City3D
{
void Builder::slum(Model &m, int t)
{
	if (t == 206)
	{
		// The louver base uses the padded composite sheet.
		m = *authored("louvers-206", {{"tile", stack({t})}});
		return;
	}

	const char *name = "fortress-";
	if (t == 195 || t == 196)
		name = "banded-tower-";
	else if (t == 201 || t == 202 || t == 205 || t == 207)
		name = "service-roof-";
	m = *authored(name + std::to_string(t),
	              {{"tile", [t](double u, double v) { return tileUV(t, u, v); }}});
}
} // namespace OpenApoc::City3D
