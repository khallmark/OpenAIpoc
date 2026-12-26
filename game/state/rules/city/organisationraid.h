#pragma once

#include "game/state/stateobject.h"
#include <vector>

namespace OpenApoc
{
class VehicleType;

class OrganisationRaid
{
  public:
	enum class Type
	{
		None = 0,
		Attack = 1,
		Raid = 2,
		Storm = 3,
		UnauthorizedVehicle = 4,
		Treaty = 5,
		Incite = 6
	};

	int nextRaidTimer = 0;

	int max_attack_vehicles = 5;
	std::vector<StateRef<VehicleType>> attack_vehicle_types;
};

}; // namespace OpenApoc
