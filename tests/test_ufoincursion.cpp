#include "framework/configfile.h"
#include "framework/logger.h"
#include "game/state/rules/city/ufoincursion.h"

using namespace OpenApoc;

// Feature-owned coverage for the UFO incursion "table/selection" half of OPE-14 (Restore UFO
// incursion selection and spawn behavior). This intentionally does NOT live in the monolithic
// test_city_rules.cpp -- see the ticket's acceptance criteria.

// UFOIncursionSlot must default-construct to all-zero / empty fields.
static bool test_slot_defaults_to_zero()
{
	UFOIncursionSlot slot;
	if (!slot.followVehicleType.empty())
	{
		LogError("UFOIncursionSlot::followVehicleType should default to empty, got \"{0}\"",
		         slot.followVehicleType);
		return false;
	}
	if (slot.zoneMode != 0 || slot.missionCounter != 0 || slot.scatter != 0 ||
	    slot.typePercent != 0 || slot.role != 0)
	{
		LogError("UFOIncursionSlot should default-construct all-zero, got zoneMode={0} "
		         "missionCounter={1} scatter={2} typePercent={3} role={4}",
		         slot.zoneMode, slot.missionCounter, slot.scatter, slot.typePercent, slot.role);
		return false;
	}
	return true;
}

// UFOIncursion's new parallel slot vectors must default-construct empty, matching the
// pre-existing primaryList/escortList/attackList lists they sit alongside.
static bool test_incursion_slot_vectors_default_empty()
{
	UFOIncursion incursion;
	if (!incursion.primarySlots.empty() || !incursion.escortSlots.empty() ||
	    !incursion.attackSlots.empty())
	{
		LogError("UFOIncursion::{{primary,escort,attack}}Slots should default-construct empty, "
		         "got sizes {0}/{1}/{2}",
		         (unsigned)incursion.primarySlots.size(), (unsigned)incursion.escortSlots.size(),
		         (unsigned)incursion.attackSlots.size());
		return false;
	}
	return true;
}

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}

	if (!test_slot_defaults_to_zero())
	{
		return EXIT_FAILURE;
	}
	if (!test_incursion_slot_vectors_default_empty())
	{
		return EXIT_FAILURE;
	}

	return EXIT_SUCCESS;
}
