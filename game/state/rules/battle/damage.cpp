#include "game/state/rules/battle/damage.h"
#include "game/state/gamestate.h"
#include "game/state/rules/doodadtype.h"

namespace OpenApoc
{

template <> const UString &StateObject<HazardType>::getPrefix()
{
	static UString prefix = "HAZARD_";
	return prefix;
}

template <> const UString &StateObject<HazardType>::getTypeName()
{
	static UString name = "HazardType";
	return name;
}

template <> sp<HazardType> StateObject<HazardType>::get(const GameState &state, const UString &id)
{
	auto it = state.hazard_types.find(id);
	if (it == state.hazard_types.end())
	{
		LogError("No hazard type matching ID \"{0}\"", id);
		return nullptr;
	}
	return it->second;
}

template <> const UString &StateObject<DamageModifier>::getPrefix()
{
	static UString prefix = "DAMAGEMODIFIER_";
	return prefix;
}

template <> const UString &StateObject<DamageModifier>::getTypeName()
{
	static UString name = "DamageModifier";
	return name;
}

template <>
sp<DamageModifier> StateObject<DamageModifier>::get(const GameState &state, const UString &id)
{
	auto it = state.damage_modifiers.find(id);
	if (it == state.damage_modifiers.end())
	{
		LogError("No damage modifier type matching ID \"{0}\"", id);
		return nullptr;
	}
	return it->second;
}

template <> const UString &StateObject<DamageType>::getPrefix()
{
	static UString prefix = "DAMAGETYPE_";
	return prefix;
}

template <> const UString &StateObject<DamageType>::getTypeName()
{
	static UString name = "DamageType";
	return name;
}

template <> sp<DamageType> StateObject<DamageType>::get(const GameState &state, const UString &id)
{
	auto it = state.damage_types.find(id);
	if (it == state.damage_types.end())
	{
		LogError("No damage type type matching ID \"{0}\"", id);
		return nullptr;
	}
	return it->second;
}

int DamageType::dealDamage(int damage, StateRef<DamageModifier> modifier) const
{
	if (modifiers.find(modifier) == modifiers.end())
	{
		LogError("Do not know how to deal damage type to modifier {0}!", modifier.id);
		return damage;
	}
	else
		return damage * modifiers.at(modifier) / 100;
}

} // namespace OpenApoc
