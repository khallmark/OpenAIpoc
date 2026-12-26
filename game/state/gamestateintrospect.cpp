#include "game/state/gamestateintrospect.h"
#include "framework/filesystem.h"
#include "framework/framework.h"
#include "framework/harness.h"
#include "framework/serialization/serialize.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battleexplosion.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battleitem.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battleunit.h"
#include "game/state/city/base.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/facility.h"
#include "game/state/city/research.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/gametime.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/agenttype.h"
#include "game/state/rules/battle/battlemap.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/rules/city/facilitytype.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/rules/city/vequipmenttype.h"
#include "game/state/savemanager.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "library/strings_format.h"
#include <map>
#include <memory>
#include <set>
#include <system_error>
#include <vector>

namespace OpenApoc
{
namespace
{

const char *loadoutSlot(EquipmentSlotType slot)
{
	switch (slot)
	{
		case EquipmentSlotType::ArmorBody:
			return "Body";
		case EquipmentSlotType::ArmorLegs:
			return "Legs";
		case EquipmentSlotType::ArmorHelmet:
			return "Helmet";
		case EquipmentSlotType::ArmorLeftHand:
			return "LeftArm";
		case EquipmentSlotType::ArmorRightHand:
			return "RightArm";
		case EquipmentSlotType::LeftHand:
			return "LeftHand";
		case EquipmentSlotType::RightHand:
			return "RightHand";
		default:
			return "General";
	}
}

const char *loadoutKind(AEquipmentType::Type type)
{
	switch (type)
	{
		case AEquipmentType::Type::Armor:
			return "Armor";
		case AEquipmentType::Type::Weapon:
			return "Weapon";
		case AEquipmentType::Type::Ammo:
			return "Ammo";
		case AEquipmentType::Type::Grenade:
			return "Grenade";
		case AEquipmentType::Type::MotionScanner:
			return "MotionScanner";
		case AEquipmentType::Type::MediKit:
			return "MediKit";
		default:
			return "Other";
	}
}

UString loadoutToken(UString text)
{
	for (auto &ch : text)
	{
		if (ch == ' ' || ch == ':' || ch == '|' || ch == '+' || ch == '~' || ch == '=')
		{
			ch = '_';
		}
	}
	return text;
}

UString describeLoadoutAgents(GameState &state)
{
	UString out;
	int n = 0;
	for (const auto &a : state.agents)
	{
		const auto &agent = a.second;
		if (!agent || agent->owner != state.getPlayer() || !agent->type ||
		    agent->type->role != AgentType::Role::Soldier || !agent->type->inventory ||
		    !agent->type->allowsDirectControl || agent->isDead())
		{
			continue;
		}
		const auto building = agent->currentBuilding
		                          ? agent->currentBuilding
		                          : (agent->currentVehicle ? agent->currentVehicle->currentBuilding
		                                                   : StateRef<Building>{});
		UString kit;
		for (const auto &e : agent->equipment)
		{
			if (!e || !e->type)
				continue;
			EquipmentSlotType slot = EquipmentSlotType::General;
			for (const auto &s : agent->getSlots())
			{
				if (s.bounds.within(e->equippedPosition))
				{
					slot = s.type;
					break;
				}
			}
			kit += (kit.empty() ? "" : "+") +
			       format("{0}~{1}~{2}~{3}~{4}", e->type.id, loadoutSlot(slot),
			              e->payloadType ? e->payloadType.id : UString("-"), e->ammo, e->armor);
		}
		out +=
		    (out.empty() ? "" : "|") +
		    format("{0}:base={1}:home={2}:vehicle={3}:speed={4}:strength={5}:accuracy={6}:kit={7}",
		           a.first, building && building->base ? building->base.id : UString("-"),
		           agent->homeBuilding && agent->homeBuilding->base ? agent->homeBuilding->base.id
		                                                            : UString("-"),
		           agent->currentVehicle ? agent->currentVehicle.id : UString("-"),
		           agent->current_stats.speed, agent->modified_stats.strength,
		           agent->modified_stats.accuracy, kit.empty() ? UString("-") : kit);
		n++;
	}
	UString selectedVehicle = "-";
	if (state.current_city && state.current_city->cityViewSelectedOwnedVehicles.size() == 1)
	{
		const auto &vehicle = state.current_city->cityViewSelectedOwnedVehicles.front();
		if (vehicle && vehicle->owner == state.getPlayer())
			selectedVehicle = vehicle.id;
	}
	return format("count={0} selected_vehicle={1} detail={2}", n, selectedVehicle,
	              out.empty() ? UString("-") : out);
}

UString describeEquipmentCatalog(GameState &state)
{
	// Player knowledge only: researched equipment present in the market, our stores or our kit.
	// No alien loadout/score tables, unseen crews, or unrevealed research statistics.
	std::set<UString> owned, knownModifiers;
	for (const auto &a : state.agents)
	{
		if (!a.second || a.second->owner != state.getPlayer())
			continue;
		for (const auto &e : a.second->equipment)
		{
			if (!e || !e->type)
				continue;
			owned.insert(e->type.id);
			if (e->payloadType)
				owned.insert(e->payloadType.id);
		}
	}
	for (const auto &a : state.agent_types)
	{
		if (!a.second || !a.second->damage_modifier)
			continue;
		for (const auto &topic : state.research.topics)
		{
			if (topic.second && !topic.second->hidden && topic.second->isComplete() &&
			    topic.second->name == a.second->name)
			{
				knownModifiers.insert(a.second->damage_modifier.id);
			}
		}
	}
	std::map<UString, std::map<UString, int>> pending;
	auto cargo = [&pending](const Cargo &c)
	{
		if (c.type == Cargo::Type::Agent && c.count > 0 && c.destination && c.destination->base)
		{
			pending[c.id][c.destination->base.id] += c.count;
		}
	};
	for (const auto &b : state.buildings)
		if (b.second)
			for (const auto &c : b.second->cargo)
				cargo(c);
	for (const auto &v : state.vehicles)
		if (v.second)
			for (const auto &c : v.second->cargo)
				cargo(c);
	UString out;
	int n = 0;
	for (const auto &entry : state.agent_equipment)
	{
		const auto &e = entry.second;
		if (!e || e->bioStorage || !e->isResearched() || e->equipscreen_size.x <= 0 ||
		    e->equipscreen_size.y <= 0)
			continue;
		UString stores, incoming;
		bool stocked = false;
		for (const auto &b : state.player_bases)
		{
			if (!b.second)
				continue;
			const auto found = b.second->inventoryAgentEquipment.find(entry.first);
			const int count = found == b.second->inventoryAgentEquipment.end() ? 0 : found->second;
			stocked |= count > 0;
			stores += (stores.empty() ? "" : "+") + format("{0}~{1}", b.first, count);
			incoming += (incoming.empty() ? "" : "+") +
			            format("{0}~{1}", b.first, pending[entry.first][b.first]);
		}
		const bool listed = e->isMarketListed(state);
		if (!listed && !stocked && !owned.count(entry.first))
			continue;
		const auto economy = state.economy.find(entry.first);
		UString ammo, modifiers;
		for (const auto &a : e->ammo_types)
		{
			if (a && a->isResearched())
				ammo += (ammo.empty() ? "" : "+") + a.id;
		}
		if (e->damage_type)
		{
			for (const auto &m : e->damage_type->modifiers)
			{
				// Terrain susceptibility and researched species are rules, not hidden enemies.
				if (knownModifiers.count(m.first.id) || m.first.id.find("TERRAIN") != UString::npos)
					modifiers +=
					    (modifiers.empty() ? "" : "+") + format("{0}~{1}", m.first.id, m.second);
			}
		}
		out += (out.empty() ? "" : "|") +
		       format("{0}:name={1}:kind={2}:slot={3}:armor={4}:weight={5}:flight={6}:damage={7}:"
		              "range={8}:"
		              "accuracy={9}:fire_ticks={10}:capacity={11}:recharge={12}:burst={13}:damage_"
		              "type={14}:"
		              "explosive={15}:ammo={16}:research=1:usable={17}:price={18}:market={19}:"
		              "store_space={20}:"
		              "stores={21}:incoming={22}:modifiers={23}:damage_modifier={24}",
		              entry.first, loadoutToken(e->name), loadoutKind(e->type),
		              loadoutSlot(AgentType::getArmorSlotType(e->body_part)), e->armor, e->weight,
		              e->provides_flight ? 1 : 0, e->damage, e->getRangeInTiles(), e->accuracy,
		              e->fire_delay, e->max_ammo, e->recharge, e->burst,
		              e->damage_type ? e->damage_type.id : UString("-"),
		              e->damage_type && e->damage_type->explosive ? 1 : 0,
		              ammo.empty() ? UString("-") : ammo,
		              e->canBeUsed(state, state.getPlayer()) ? 1 : 0,
		              listed && economy != state.economy.end() ? economy->second.currentPrice : 0,
		              listed && economy != state.economy.end() ? economy->second.currentStock : 0,
		              e->store_space, stores.empty() ? UString("-") : stores,
		              incoming.empty() ? UString("-") : incoming,
		              modifiers.empty() ? UString("-") : modifiers,
		              e->damage_modifier ? e->damage_modifier.id : UString("-"));
		n++;
	}
	return format("count={0} purchase_base={1} difficulty={2} detail={3}", n,
	              state.current_base ? state.current_base.id : UString("-"), state.difficulty,
	              out.empty() ? UString("-") : out);
}

UString describeTime(GameState &state)
{
	const auto &t = state.gameTime;
	return format("ticks={0} day={1} week={2} time={3} date={4}", t.getTicks(), t.getDay(),
	              t.getWeek(), t.getShortTimeString(), t.getShortDateString());
}

UString describeFunds(GameState &state)
{
	const auto player = state.getPlayer();
	if (!player)
	{
		return "balance=? income=? (no player organisation)";
	}
	// The actual game-over condition, and it is a one-way latch: weeklyPlayerUpdate sets
	// fundingTerminated when the score of the weeks *before* the one being assessed is below
	// -2400 (or the government turns Hostile), zeroes income, and nothing anywhere resets it.
	// So this is a countdown, not a dip to recover from. margin_to_cutoff is what the next Monday
	// tests -- every finished week, already fixed; margin_after_next also counts this week's
	// running score, which the Monday after next tests.
	const int total = state.totalScore.getTotal();
	const int week = state.weekScore.getTotal();
	const auto &score = state.totalScore;
	return format("balance={0} income={1} score_total={2} score_week={3} funding_terminated={4} "
	              "margin_to_cutoff={5} margin_after_next={6} tactical={7} research={8} "
	              "incidents={9} ufos_downed={10} craft_lost={11} incursions={12} "
	              "city_damage={13} alien_buildings={14}",
	              player->balance, player->income, total, week, state.fundingTerminated ? 1 : 0,
	              (total - week) - (-2400), total - (-2400), score.tacticalMissions,
	              score.researchCompleted, score.alienIncidents, score.craftShotDownUFO,
	              score.craftShotDownXCom, score.incursions, score.cityDamage,
	              score.alienBuildingsDestroyed);
}

UString describeBases(GameState &state)
{
	size_t facilities = 0;
	for (const auto &b : state.player_bases)
	{
		if (b.second)
		{
			facilities += b.second->facilities.size();
		}
	}
	return format("bases={0} facilities={1}", state.player_bases.size(), facilities);
}

UString describeResearch(GameState &state)
{
	size_t complete = 0;
	size_t total = 0;
	for (const auto &t : state.research.topics)
	{
		if (!t.second)
		{
			continue;
		}
		total++;
		if (t.second->isComplete())
		{
			complete++;
		}
	}
	size_t labs = 0;
	size_t busyLabs = 0;
	for (const auto &l : state.research.labs)
	{
		if (!l.second)
		{
			continue;
		}
		labs++;
		if (l.second->current_project)
		{
			busyLabs++;
		}
	}
	// Per-lab detail, and how many topics could be started right now. Research throughput is the
	// gate on everything after the early game -- dimension travel, the alien-building chain, the
	// victory raid -- and "labs_busy=1 of 5" is invisible in a bare completion count. This is the
	// campaign's progress meter: without it there is no way to tell a campaign that is advancing
	// from one that is quietly spinning.
	// Only labs backed by a *built* facility at a player base can be given a project at all:
	// ResearchScreen lists facilities with buildTime == 0 (researchscreen.cpp:72-88), not the
	// global research.labs map. Counting the global map made "labs_busy=2 of 5" look like a
	// stuck driver when two of those five had no built facility behind them and a third was a
	// Workshop, which takes manufacturing, not research. Report what is actually assignable.
	std::set<UString> builtLabs;
	for (const auto &b : state.player_bases)
	{
		if (!b.second)
		{
			continue;
		}
		for (const auto &f : b.second->facilities)
		{
			if (f && f->lab && f->buildTime == 0)
			{
				builtLabs.insert(f->lab.id);
			}
		}
	}
	size_t assignable = 0, assignableBusy = 0;
	UString labDetail;
	for (const auto &l : state.research.labs)
	{
		if (!l.second)
		{
			continue;
		}
		const bool built = builtLabs.count(l.first) > 0;
		if (built)
		{
			assignable++;
			if (l.second->current_project)
			{
				assignableBusy++;
			}
		}
		const char *kind = l.second->type == ResearchTopic::Type::BioChem   ? "biochem"
		                   : l.second->type == ResearchTopic::Type::Physics ? "physics"
		                                                                    : "engineering";
		// Staffing and progress, not just "is something assigned". Lab::update returns
		// immediately when getTotalSkill() is zero (research.cpp:445-449), so a lab with a
		// project and no scientists in it looks busy and advances nothing, for ever.
		const int skill = l.second->getTotalSkill();
		const auto &proj = l.second->current_project;
		labDetail +=
		    (labDetail.empty() ? "" : "|") +
		    format("{0}:{1}:{2}:staff={3}:skill={4}:size={5}:{6}", l.first, kind,
		           built ? "built" : "unbuilt", l.second->assigned_agents.size(), skill,
		           l.second->size == ResearchTopic::LabSize::Large ? "large" : "small",
		           proj ? format("{0}({1}/{2})", proj.id, proj->man_hours_progress, proj->man_hours)
		                : UString("idle"));
	}
	// Topics that are unlocked, unfinished and not already running somewhere. Dependency
	// satisfaction is evaluated against the first player base, which is where the labs are.
	size_t startable = 0;
	if (!state.player_bases.empty())
	{
		const StateRef<Base> base{&state, state.player_bases.begin()->first};
		for (const auto &t : state.research.topics)
		{
			// Hidden topics are permanently excluded from the research selection UI
			// (researchselect.cpp:234), so counting them made startable wildly misleading --
			// it read 28 while every lab genuinely had nothing left to be offered.
			if (!t.second || t.second->isComplete() || t.second->current_lab || t.second->hidden ||
			    !t.second->dependencies.satisfied(base))
			{
				continue;
			}
			startable++;
		}
	}
	return format("topics={0} complete={1} labs={2} labs_busy={3} assignable={4} "
	              "assignable_busy={5} startable={6} labs_detail={7}",
	              total, complete, labs, busyLabs, assignable, assignableBusy, startable,
	              labDetail.empty() ? UString("-") : labDetail);
}

UString describeOrgs(GameState &state)
{
	const auto player = state.getPlayer();
	size_t hostile = 0;
	size_t allied = 0;
	int infiltration = 0;
	for (const auto &o : state.organisations)
	{
		if (!o.second || o.first == player.id)
		{
			continue;
		}
		infiltration += o.second->infiltrationValue;
		const auto rel = o.second->isRelatedTo(player);
		if (rel == Organisation::Relation::Hostile)
		{
			hostile++;
		}
		else if (rel == Organisation::Relation::Allied)
		{
			allied++;
		}
	}
	return format("orgs={0} hostile={1} allied={2} infiltration_sum={3}",
	              state.organisations.size(), hostile, allied, infiltration);
}

UString describeVehicles(GameState &state)
{
	const auto player = state.getPlayer();
	const auto aliens = state.getAliens();
	size_t mine = 0;
	size_t ufos = 0;
	size_t ufosHere = 0;
	size_t crashed = 0;
	for (const auto &v : state.vehicles)
	{
		const auto &vehicle = v.second;
		if (!vehicle || !vehicle->owner)
		{
			continue;
		}
		if (vehicle->owner.id == player.id)
		{
			mine++;
		}
		else if (vehicle->owner.id == aliens.id)
		{
			ufos++;
			// Only craft with a tileObject on the current city are actually on the map and
			// therefore targetable; the rest are in the other dimension or not yet spawned.
			// Reporting only the total made "11 UFOs" look targetable when none were.
			if (vehicle->tileObject && vehicle->city == state.current_city)
			{
				ufosHere++;
			}
			if (vehicle->crashed)
			{
				crashed++;
			}
		}
	}
	// Recovering a wreck needs a Soldier aboard (cityview.cpp:1069-1090), so "do we have a
	// crewed craft" decides whether the whole artifact/research chain can start at all.
	size_t crewed = 0;
	for (const auto &v : state.vehicles)
	{
		const auto &vehicle = v.second;
		if (!vehicle || !vehicle->owner || vehicle->owner.id != player.id)
		{
			continue;
		}
		for (const auto &a : vehicle->currentAgents)
		{
			if (a && a->type && a->type->role == AgentType::Role::Soldier)
			{
				crewed++;
				break;
			}
		}
	}
	return format("player_vehicles={0} crewed={1} ufos={2} ufos_in_city={3} ufos_crashed={4} "
	              "next_invasion={5}",
	              mine, crewed, ufos, ufosHere, crashed, state.nextInvasion);
}

// Turbo (city Speed5) is silently downgraded to Speed1 whenever canTurbo() is false, which is the
// dominant reason an automated run stops making progress. Surface the gate and its causes so a
// driver can react instead of stalling.
UString describeTurbo(GameState &state)
{
	TurboBlockers counts;
	const bool allowed = checkCityTurbo(state, &counts);
	const size_t projectiles = state.current_city ? state.current_city->projectiles.size() : 0;
	return format("can_turbo={0} hostiles={1} attack_missions={2} projectiles={3}", allowed ? 1 : 0,
	              counts.hostiles, counts.attackMissions, projectiles);
}

UString describeAgents(GameState &state)
{
	const auto player = state.getPlayer();
	size_t mine = 0, soldiers = 0, soldiersFit = 0, armed = 0, atBase = 0, unarmedAtBase = 0;
	for (const auto &a : state.agents)
	{
		const auto &agent = a.second;
		if (!agent || !agent->owner || agent->owner.id != player.id)
		{
			continue;
		}
		mine++;
		if (!agent->type || agent->type->role != AgentType::Role::Soldier)
		{
			continue;
		}
		soldiers++;
		// Soldiers are lost permanently, and a campaign that cannot replace them runs out of
		// people to send. A wounded soldier still exists but cannot be dispatched, so "how many
		// can actually go on a mission" is the number that matters.
		if (!agent->isDead() && agent->modified_stats.health > 0)
		{
			soldiersFit++;
		}
		bool hasWeapon = false;
		for (const auto &e : agent->equipment)
		{
			if (e && e->type && e->type->type == AEquipmentType::Type::Weapon)
			{
				hasWeapon = true;
				break;
			}
		}
		if (hasWeapon)
		{
			armed++;
		}
		// Only a soldier standing in a base (itself, or aboard a craft parked in one) can be
		// handed equipment from that base's stores: the equip screen builds its inventory from
		// the FRONT agent's base, so a soldier out on a mission or still in transit shows an
		// empty inventory and every attempt to arm them silently changes nothing. Same chain as
		// AEquipScreen::getAgentBase.
		const auto &building = agent->currentBuilding
		                           ? agent->currentBuilding
		                           : (agent->currentVehicle ? agent->currentVehicle->currentBuilding
		                                                    : agent->currentBuilding);
		if (building && building->base && !agent->isDead())
		{
			atBase++;
			if (!hasWeapon)
			{
				unarmedAtBase++;
			}
		}
	}
	return format("agents_total={0} agents_player={1} soldiers={2} soldiers_fit={3} armed={4} "
	              "soldiers_at_base={5} unarmed_at_base={6}",
	              state.agents.size(), mine, soldiers, soldiersFit, armed, atBase, unarmedAtBase);
}

UString describeBattle(GameState &state)
{
	if (!state.current_battle)
	{
		return "in_battle=0";
	}
	const auto &battle = *state.current_battle;
	const auto player = state.getPlayer();
	size_t mine = 0, mineAlive = 0, hostiles = 0, hostilesAlive = 0, retreated = 0;
	for (const auto &u : battle.units)
	{
		const auto &unit = u.second;
		if (!unit || !unit->owner)
		{
			continue;
		}
		const bool isMine = unit->owner.id == player.id;
		if (isMine)
		{
			mine++;
			if (!unit->isDead())
			{
				mineAlive++;
			}
			if (unit->retreated)
			{
				retreated++;
			}
		}
		else
		{
			hostiles++;
			if (!unit->isDead())
			{
				hostilesAlive++;
			}
		}
	}
	// Battle::exitBattle credits alien raids using buildingDisabled, even after evacuation.
	// playerWon reports field control independently of the raid objective.
	// The mission type decides whether leaving is survivable. Withdrawing from a base defence
	// forfeits the base itself -- every facility goes "unbuilt", the labs and stores go with it,
	// and the campaign is over shortly after. A driver that cannot tell a base defence from an
	// ordinary crash site will eventually retreat from one and lose the game to a rule it never
	// saw.
	UString missionType = "unknown";
	switch (battle.mission_type)
	{
		case Battle::MissionType::AlienExtermination:
			missionType = "extermination";
			break;
		case Battle::MissionType::RaidAliens:
			missionType = "raid_aliens";
			break;
		case Battle::MissionType::BaseDefense:
			missionType = "base_defense";
			break;
		case Battle::MissionType::RaidHumans:
			missionType = "raid_humans";
			break;
		case Battle::MissionType::UfoRecovery:
			missionType = "ufo_recovery";
			break;
	}
	return format("player_won={0} building_disabled={1} ", battle.playerWon ? 1 : 0,
	              battle.buildingDisabled ? 1 : 0) +
	       format("in_battle=1 mode={0} units={1} mine={2} mine_alive={3} mine_retreated={4} "
	              "foes={5} foes_alive={6} hazards={7} mission_type={8} bases={9}",
	              battle.mode == Battle::Mode::RealTime ? "rt" : "tb", battle.units.size(), mine,
	              mineAlive, retreated, hostiles, hostilesAlive, battle.hazards.size(), missionType,
	              state.player_bases.size());
}

UString describeStage(GameState &state)
{
	const bool inBattle = state.current_battle != nullptr;
	return format("in_battle={0} city={1} defeated={2}", inBattle ? 1 : 0,
	              state.current_city ? state.current_city.id : UString("none"),
	              state.player_bases.empty() ? 1 : 0);
}

} // namespace

StateRef<Building> nextRaidableAlienBuilding(GameState &state)
{
	const auto city = state.cities.find("CITYMAP_ALIEN");
	if (city == state.cities.end() || !city->second)
	{
		return {};
	}
	// The topic suffix is the building function, not its place in the raid sequence.
	StateRef<Building> next;
	for (const auto &ref : city->second->buildings)
	{
		const auto b = ref.getSp();
		if (b && b->owner == state.getAliens() && b->accessTopic && b->accessTopic->isComplete() &&
		    b->isAlive() && (!next || b->accessTopic->order < next->accessTopic->order))
		{
			next = ref;
		}
	}
	return next;
}

UString introspectGameState(GameState &state, const UString &query)
{
	// Checkpointing for long unattended runs: a multi-day campaign needs to survive a crash or a
	// restart. Uses the synchronous low-level serializer rather than SaveManager, which is async
	// and needs a LoadingScreen stage; resume by relaunching with --Game.Load=<path>.
	if (query.size() > 5 && to_lower(query.substr(0, 5)) == "save ")
	{
		const auto path = query.substr(5);
		// Long runs save over the same checkpoint, so a failed save must not cost them the last.
		// A save can replace a directory; refuse, as a mistyped path would delete its contents.
		std::error_code error;
		const auto archive = SerializationArchive::createArchive();
		if (fs::is_directory(path, error) || !state.serialize(archive.get()) ||
		    !writeArchiveWithBackup(archive.get(), path, true))
		{
			return "";
		}
		return format("saved={0}", path);
	}
	const auto q = to_lower(query);
	if (q == "time")
	{
		return describeTime(state);
	}
	if (q == "funds")
	{
		return describeFunds(state);
	}
	if (q == "bases")
	{
		return describeBases(state);
	}
	if (q == "research")
	{
		return describeResearch(state);
	}
	if (q == "orgs")
	{
		return describeOrgs(state);
	}
	// Per-wreck detail. ufos_crashed counts vehicle->crashed alone, while centre_on_crash also
	// demands a live tileObject in the current city -- so a wreck can be counted and still be
	// unfindable, which is exactly how recovery failed silently with wrecks on the map.
	// What the armoury actually holds. Applying an equipment template re-equips an agent from
	// base stores, so "the template did nothing" and "the stores are empty" look identical from
	// outside -- and buying is not instantaneous, purchases arrive as cargo.
	// Equipment template slots. Applying a template strips the agent first and re-equips from
	// stores, so applying an *empty* one disarms everybody -- which is exactly what happened
	// when the template was captured from a row that turned out not to be an armed soldier
	// (armed went 10 -> 4). The driver has to be able to check the template took before it
	// applies it down the roster.
	if (q == "templates")
	{
		UString out;
		for (size_t i = 0; i < state.agentEquipmentTemplates.size(); i++)
		{
			const auto &t = state.agentEquipmentTemplates[i];
			size_t weapons = 0;
			for (const auto &e : t.equipment)
			{
				if (e.type && e.type->type == AEquipmentType::Type::Weapon)
				{
					weapons++;
				}
			}
			// The item ids matter, not just the counts: applying a template re-equips those
			// exact types from stores, so the driver has to be able to buy the very things the
			// template names. Without this it buys plausible weapons, applies the template, and
			// arms nobody.
			UString names;
			for (const auto &e : t.equipment)
			{
				if (e.type)
				{
					names += (names.empty() ? "" : "+") + e.type.id;
				}
			}
			out += (out.empty() ? "" : "|") + format("{0}:items={1},weapons={2},types={3}", i,
			                                         t.equipment.size(), weapons,
			                                         names.empty() ? UString("-") : names);
		}
		return format("templates={0} detail={1}", state.agentEquipmentTemplates.size(),
		              out.empty() ? UString("-") : out);
	}
	// The alien-dimension buildings, which are the whole endgame. Each one is gated on its own
	// accessTopic being researched (buildingscreen.cpp:112-122); winning its raid force-completes
	// the unlock for the next. The last one carries victory=true, and beating it is the only
	// thing in the game that fires GameWon (battle.cpp:3506-3592). A driver needs to know
	// which link of that chain it is standing on.
	// The topics ResearchSelect would offer for the lab currently being viewed, in the same
	// order and with the same filtering (researchselect.cpp:222-240), so the driver can pick a
	// specific project by name instead of guessing a row. That matters because the route to
	// victory runs through particular topics -- RESEARCH_ADVANCED_WORKSHOP to unlock the large
	// workshop, then RESEARCH_ALIEN_BUILDING_0..9 -- and picking row 0 gets whatever happens to
	// be first.
	// Everything the engine knows about one topic, by id. The XML in data/common_patch is only a
	// patch over data extracted from the player's original game, so questions like "does
	// MANUFACTURE_BIO-TRANSPORT actually have prerequisites in the merged data" cannot be
	// answered by reading the repo -- only by asking the running game.
	if (q.size() > 6 && q.substr(0, 6) == "topic ")
	{
		const auto id = query.substr(6);
		const auto it = state.research.topics.find(id);
		if (it == state.research.topics.end() || !it->second)
		{
			return format("found=0 id={0}", id);
		}
		const auto &t = it->second;
		const char *kind = t->type == ResearchTopic::Type::BioChem   ? "biochem"
		                   : t->type == ResearchTopic::Type::Physics ? "physics"
		                                                             : "engineering";
		bool satisfied = false;
		if (!state.player_bases.empty())
		{
			const StateRef<Base> base{&state, state.player_bases.begin()->first};
			satisfied = t->dependencies.satisfied(base);
		}
		return format("found=1 id={0} type={1} complete={2} hidden={3} started={4} "
		              "large={5} deps_satisfied={6} man_hours={7}/{8} cost={9}",
		              id, kind, t->isComplete() ? 1 : 0, t->hidden ? 1 : 0, t->started ? 1 : 0,
		              t->required_lab_size == ResearchTopic::LabSize::Large ? 1 : 0,
		              satisfied ? 1 : 0, t->man_hours_progress, t->man_hours, t->cost);
	}
	if (q == "research_options")
	{
		if (!state.current_base)
		{
			return UString("options=0 detail=-");
		}
		const auto facility = state.current_base->selectedLab.lock();
		if (!facility || !facility->lab)
		{
			return UString("options=0 lab=none detail=-");
		}
		const auto lab = facility->lab;
		const StateRef<Base> base{&state, state.player_bases.begin()->first};
		// topic_list holds bare shared_ptrs; ids live in the topics map, so index back by pointer.
		std::map<const ResearchTopic *, UString> ids;
		for (const auto &kv : state.research.topics)
		{
			if (kv.second)
			{
				ids[kv.second.get()] = kv.first;
			}
		}
		UString out;
		size_t idx = 0;
		for (const auto &t : state.research.topic_list)
		{
			if (!t || t->type != lab->type)
			{
				continue;
			}
			if ((!t->dependencies.satisfied(base) && !t->started) || t->hidden)
			{
				continue;
			}
			const bool tooLarge = t->required_lab_size == ResearchTopic::LabSize::Large &&
			                      lab->size == ResearchTopic::LabSize::Small;
			const auto found = ids.find(t.get());
			bool running = false;
			for (const auto &entry : state.research.labs)
			{
				if (entry.second && entry.second->current_project.getSp() == t)
				{
					running = true;
					break;
				}
			}
			out += (out.empty() ? "" : "|") +
			       format("{0}={1},done={2},big={3},running={4},affordable={5}", idx,
			              found == ids.end() ? UString("?") : found->second,
			              t->isComplete() ? 1 : 0, tooLarge ? 1 : 0, running ? 1 : 0,
			              t->type != ResearchTopic::Type::Engineering ||
			                      state.getPlayer()->balance >= t->cost
			                  ? 1
			                  : 0);
			idx++;
		}
		const char *kind = lab->type == ResearchTopic::Type::Engineering ? "engineering"
		                   : lab->type == ResearchTopic::Type::Physics   ? "physics"
		                                                                 : "biochem";
		return format("options={0} lab={1} type={2} current={3} detail={4}", idx, lab.id, kind,
		              lab->current_project ? lab->current_project.id : UString("-"),
		              out.empty() ? UString("-") : out);
	}
	// The facility types BaseScreen would offer, in the order it builds its list
	// (basescreen.cpp:80-93: state.facility_types, filtered by isVisible()). Placement is a
	// hover-and-drag onto the base grid and every row is an identically-named Graphic, so
	// position in this list is the only way to know which row is which -- and the driver needs
	// the advanced physics lab and workshop specifically: gate craft require Large labs, while
	// the starting base has only small ones.
	if (q == "facilities")
	{
		UString out;
		UString costs;
		size_t idx = 0;
		for (const auto &f : state.facility_types)
		{
			if (!f.second || !f.second->isVisible())
			{
				continue;
			}
			out += (out.empty() ? "" : "|") + format("{0}={1}", idx, f.first);
			costs += (costs.empty() ? "" : "|") + format("{0}={1}", f.first, f.second->buildCost);
			idx++;
		}
		UString built;
		size_t pending = 0;
		// The base screen draws this plan: rows from the top, '.' for floor that can be built on.
		UString floor;
		UString rooms;
		int beds = 0, sleepers = 0;
		if (state.current_base)
		{
			auto &base = *state.current_base;
			beds = base.getCapacityTotal(FacilityType::Capacity::Quarters);
			sleepers = base.getCapacityUsed(state, FacilityType::Capacity::Quarters);
			for (int y = 0; y < Base::SIZE; y++)
			{
				floor += y > 0 ? "/" : "";
				for (int x = 0; x < Base::SIZE; x++)
				{
					floor += base.corridors[x][y] ? "." : "#";
				}
			}
			for (const auto &fac : state.current_base->facilities)
			{
				if (!fac || !fac->type)
				{
					continue;
				}
				if (fac->buildTime > 0)
				{
					pending++;
				}
				built +=
				    (built.empty() ? "" : ",") + format("{0}:{1}", fac->type.id, fac->buildTime);
				rooms +=
				    (rooms.empty() ? "" : "|") + format("{0}:{1}:{2}:{3}", fac->type.id, fac->pos.x,
				                                        fac->pos.y, fac->type->size);
			}
		}
		return format("buildable={0} pending={1} offer={2} base={3} costs={4} floor={5} rooms={6} "
		              "beds={7} sleepers={8}",
		              idx, pending, out.empty() ? UString("-") : out,
		              built.empty() ? UString("-") : built, costs.empty() ? UString("-") : costs,
		              floor.empty() ? UString("-") : floor, rooms.empty() ? UString("-") : rooms,
		              beds, sleepers);
	}
	// Which craft unlock what when recovered. Recovering a UFO force-completes its type's
	// researchUnlock list (cityview.cpp:4376-4379), and that is the *only* way hidden UFO unlock
	// topics complete -- they are excluded from the manual research
	// list for good. None of this is in data/: vehicle types come from the extractor, so the repo
	// cannot answer "which UFO do I need to shoot down", only the running game can.
	if (q == "ufo_types")
	{
		UString out;
		size_t n = 0;
		for (const auto &v : state.vehicle_types)
		{
			if (!v.second || v.second->researchUnlock.empty())
			{
				continue;
			}
			UString unlocks;
			for (const auto &u : v.second->researchUnlock)
			{
				unlocks += (unlocks.empty() ? "" : "+") + u.id;
			}
			// battle_map is what decides whether recovering this craft costs a battle at all:
			// UfoRecoveryBegin only starts a mission when the type has one, and otherwise fires
			// UfoRecoveryUnmanned, which unlocks only the craft's own type.
			n++;
			out += (out.empty() ? "" : "|") +
			       format("{0}:battle={1}=>{2}", v.first, v.second->battle_map ? 1 : 0, unlocks);
		}
		return format("types_with_unlocks={0} detail={1}", n, out.empty() ? UString("-") : out);
	}
	// Human-city buildings that actually contain aliens right now, plus how the player stands
	// with the government. Investigating a building and finding nothing costs the owner
	// -5 - difficulty relation every time (buildingscreen.cpp:154-166), and alien crews relocate
	// between buildings on a timer -- so answering stale alerts steadily angers organisations.
	// If that organisation is the government, weeklyPlayerUpdate latches fundingTerminated and
	// income is gone permanently, which is how a campaign died at score -1312, nowhere near the
	// -2400 score cutoff.
	// Which of our craft can actually engage a UFO: flying, alive, and carrying a weapon. Sending
	// a Stormdog -- a road vehicle -- after an airborne UFO is not interception, it is a craft
	// wandering the streets while the UFO bombs the city. Reported in list order so the driver
	// can pick the right icons out of OWNED_VEHICLE_LIST.
	if (q == "equipment_catalog")
	{
		return describeEquipmentCatalog(state);
	}
	if (q == "loadout_agents")
	{
		return describeLoadoutAgents(state);
	}
	if (q == "buyable_guns")
	{
		// Which agent weapons the market will actually sell, and how hard they hit. The driver
		// had been stocking the armoury from its own equipment template, which names the exact
		// rifles the starting squad happened to carry -- and those cannot always be re-bought, so
		// the armoury stayed empty and recruits went unarmed while a campaign fielded six armed
		// soldiers of fifteen. Buying by capability instead of by name fixes that at the source.
		UString out;
		int n = 0;
		for (auto &et : state.agent_equipment)
		{
			const auto econ = state.economy.find(et.first);
			if (econ == state.economy.end() || !et.second)
			{
				continue;
			}
			if (econ->second.currentStock <= 0)
			{
				continue;
			}
			if (et.second->type != AEquipmentType::Type::Weapon)
			{
				continue;
			}
			if (!et.second->research_dependency.satisfied())
			{
				continue;
			}
			UString name = et.second->name;
			std::replace(name.begin(), name.end(), ' ', '_');
			int damage = et.second->damage;
			// A weapon that fires ammunition reports its damage on the ammo, not the gun.
			if (damage == 0 && !et.second->ammo_types.empty())
			{
				const auto &ammo = *et.second->ammo_types.begin();
				if (ammo)
				{
					damage = ammo->damage;
				}
			}
			if (n++ > 0)
			{
				out += "|";
			}
			out += format("{0}:damage={1}:price={2}:stock={3}", name, damage,
			              econ->second.currentPrice, econ->second.currentStock);
		}
		return format("count={0} detail={1}", n, out.empty() ? UString("-") : out);
	}
	if (q == "buyable_craft")
	{
		// Which craft can actually be bought, and crucially which of them FLY. Every campaign
		// starts with road vehicles only -- Stormdog, Wolfhound APC, a road bike -- so a driver
		// that buys "a vehicle" buys another thing that cannot reach a UFO, and the city is left
		// undefended while incursions and city damage bleed the score to death. The buy screen
		// offers exactly the types present in the economy (transactionscreen.cpp:217-220).
		UString out;
		int n = 0;
		for (auto &vt : state.vehicle_types)
		{
			const auto econ = state.economy.find(vt.first);
			if (econ == state.economy.end() || !vt.second)
			{
				continue;
			}
			if (econ->second.currentStock <= 0)
			{
				continue;
			}
			int weaponSlots = 0;
			for (auto &slot : vt.second->equipment_layout_slots)
			{
				if (slot.type == EquipmentSlotType::VehicleWeapon)
				{
					weaponSlots++;
				}
			}
			UString name = vt.second->name;
			std::replace(name.begin(), name.end(), ' ', '_');
			// Seats the craft will have when delivered: the type's own plus whatever its default
			// loadout adds. A driver sizing a squad has to know this BEFORE buying, because the
			// assignment screen silently seats only as many agents as there are seats.
			std::vector<sp<VEquipmentType>> loadout;
			for (const auto &pair : vt.second->initial_equipment_list)
			{
				if (pair.second)
				{
					loadout.push_back(pair.second.getSp());
				}
			}
			const int pax = vt.second->getMaxPassengers(loadout.begin(), loadout.end());
			if (n++ > 0)
			{
				out += "|";
			}
			out += format("{0}:flying={1}:weapons={2}:price={3}:stock={4}:pax={5}", name,
			              vt.second->type == VehicleType::Type::Flying ? 1 : 0, weaponSlots,
			              econ->second.currentPrice, econ->second.currentStock, pax);
		}
		return format("count={0} detail={1}", n, out.empty() ? UString("-") : out);
	}
	if (q == "interceptors")
	{
		const auto player = state.getPlayer();
		UString out;
		size_t idx = 0, usable = 0;
		for (const auto &v : state.vehicles)
		{
			const auto &veh = v.second;
			if (!veh || !veh->owner || veh->owner.id != player.id || veh->isDead())
			{
				continue;
			}
			const bool flying = veh->type && veh->type->type == VehicleType::Type::Flying;
			bool armed = false;
			for (const auto &e : veh->equipment)
			{
				if (e && e->type && e->type->type == EquipmentSlotType::VehicleWeapon)
				{
					armed = true;
					break;
				}
			}
			if (flying && armed)
			{
				usable++;
			}
			// Craft names contain spaces ("Valkyrie Interceptor 1") and the reply parser splits
			// fields on whitespace, so an unescaped name silently truncates the record and every
			// flag after it is lost -- which read as "no armed flying craft available" while
			// three were sitting on the pad.
			UString safeName = veh->name;
			std::replace(safeName.begin(), safeName.end(), ' ', '_');
			// Soldiers aboard too: recovering a wreck needs a *flying* craft carrying troops.
			// Picking the first crewed craft regardless of type selected a Stormdog -- a road
			// vehicle -- and every recovery was refused, which stalls the entire research chain
			// since UFO recovery is what unlocks it.
			size_t crew = 0, fighters = 0;
			for (const auto &a : veh->currentAgents)
			{
				if (a && a->type && a->type->role == AgentType::Role::Soldier)
				{
					crew++;
					// Soldiers aboard who carry a weapon: the only ones a raid will send in.
					for (const auto &e : a->equipment)
					{
						if (e && e->type && e->type->type == AEquipmentType::Type::Weapon)
						{
							fighters++;
							break;
						}
					}
				}
			}
			// hasDimensionShifter is the sole gate on crossing into the alien city
			// (vehiclemission.cpp GotoPortal: without it the craft is stranded or crashes on
			// arrival), so the driver has to be able to tell which craft can make the trip.
			// Passenger CAPACITY, not passengers aboard. crew= reports who is currently
			// carried, which is a different question: an empty troop transport reports crew=0
			// and looks indistinguishable from a pure fighter. A driver picking gate sentries on
			// crew=0 will happily send the APC that carries the squad, and losing it is what
			// left a whole campaign unable to fly a single ground mission.
			const int pax = veh->getMaxPassengers();
			// Where the craft sits in the base's assignment screen, or -1 when it is not parked
			// at the current base. BuildingScreen lists the player's vehicles that are in that
			// building in state.vehicles order (agentassignment.cpp updateLocation), so a craft's
			// row is its rank among those -- which is NOT its index in this list, because this
			// list also holds craft that are out on a mission. Driving "row 0" meant whatever
			// happened to be parked first: a road bike, a hoverbike, anything but the transport.
			int row = -1;
			const auto curBase = state.current_base;
			if (curBase && curBase->building && veh->currentBuilding == curBase->building)
			{
				row = 0;
				for (const auto &other : state.vehicles)
				{
					if (other.second == veh)
					{
						break;
					}
					if (other.second && other.second->owner &&
					    other.second->owner.id == player.id &&
					    other.second->currentBuilding == curBase->building)
					{
						row++;
					}
				}
			}
			bool portal = false;
			for (const auto &mission : veh->missions)
			{
				portal = portal || mission.type == VehicleMission::MissionType::GotoPortal;
			}
			Vec3<int> place = veh->position;
			if (veh->currentBuilding && !veh->currentBuilding->landingPadLocations.empty())
			{
				place = *veh->currentBuilding->landingPadLocations.begin();
			}
			out += (out.empty() ? "" : "|") +
			       format("{0}:{1}:flying={2},armed={3},crew={4},shifter={5},pax={6},city={7},"
			              "transit={8},home={9},id={10},portal={11},row={12},fighters={13},"
			              "at={14},idle={15},x={16},y={17},bio={18}",
			              idx, safeName, flying ? 1 : 0, armed ? 1 : 0, crew,
			              veh->hasDimensionShifter() ? 1 : 0, pax, veh->city.id,
			              veh->betweenDimensions ? 1 : 0,
			              veh->currentBuilding && veh->currentBuilding == veh->homeBuilding ? 1 : 0,
			              v.first, portal ? 1 : 0, row, fighters,
			              // Where it is parked, and whether it has orders: a crewed craft parked
			              // at someone else's building with none is a squad nobody is using.
			              veh->currentBuilding ? veh->currentBuilding.id : UString("-"),
			              veh->missions.empty() ? 1 : 0, place.x, place.y, veh->getMaxBio());
			idx++;
		}
		return format("craft={0} interceptors={1} detail={2}", idx, usable,
		              out.empty() ? UString("-") : out);
	}
	if (q == "infiltrated")
	{
		const auto player = state.getPlayer();
		size_t n = 0;
		UString out;
		if (state.current_city)
		{
			for (const auto &ref : state.current_city->buildings)
			{
				const auto b = ref.getSp();
				if (!b || b->current_crew.empty())
				{
					continue;
				}
				size_t crew = 0;
				for (const auto &c : b->current_crew)
				{
					crew += c.second;
				}
				if (crew == 0)
				{
					continue;
				}
				n++;
				if (n <= 12)
				{
					out += (out.empty() ? "" : "|") + format("{0}:crew={1}", ref.id, crew);
				}
			}
		}
		int govRelation = 0;
		if (state.government && player)
		{
			govRelation = (int)state.government->getRelationTo(player);
		}
		return format("infiltrated={0} gov_relation={1} detail={2}", n, govRelation,
		              out.empty() ? UString("-") : out);
	}
	if (q == "alien_buildings")
	{
		const auto it = state.cities.find("CITYMAP_ALIEN");
		if (it == state.cities.end() || !it->second)
		{
			return UString("alien_buildings=0 detail=-");
		}
		const auto aliens = state.getAliens();
		size_t n = 0, raidable = 0;
		UString out;
		// City::buildings is a vector of StateRef<Building>, not a map.
		for (const auto &ref : it->second->buildings)
		{
			const auto bld = ref.getSp();
			if (!bld)
			{
				continue;
			}
			n++;
			const bool mine = bld->owner && bld->owner.id == aliens.id;
			const bool open = bld->accessTopic && bld->accessTopic->isComplete();
			const bool alive = bld->isAlive();
			if (mine && open && alive)
			{
				raidable++;
			}
			out += (out.empty() ? "" : "|") +
			       format("{0}:topic={1},open={2},alien={3},victory={4},alive={5}", ref.id,
			              bld->accessTopic ? bld->accessTopic.id : UString("-"), open ? 1 : 0,
			              mine ? 1 : 0, bld->victory ? 1 : 0, alive ? 1 : 0);
		}
		return format("alien_buildings={0} raidable={1} current_city={2} detail={3}", n, raidable,
		              state.current_city ? state.current_city.id : UString("none"),
		              out.empty() ? UString("-") : out);
	}
	if (q == "loot")
	{
		// The whole armoury, with the one fact that decides whether an item can be sold: has its
		// research been done. AllOutWar's guide is emphatic that captured gear is the campaign's
		// main income -- disruptors at $2500, boomeroids around $900 -- and equally emphatic that
		// it must be RESEARCHED first. So report the count and the research state per item, and
		// let the driver keep one of anything still unresearched rather than selling the only
		// specimen and stalling its own tech tree.
		UString out;
		int n = 0;
		std::map<UString, std::pair<int, int>> merged; // id -> (count, researched)
		for (const auto &b : state.player_bases)
		{
			if (!b.second)
			{
				continue;
			}
			for (const auto &e : b.second->inventoryAgentEquipment)
			{
				if (e.second == 0)
				{
					continue;
				}
				const auto type = StateRef<AEquipmentType>{&state, e.first};
				const int done = (type && type->research_dependency.satisfied()) ? 1 : 0;
				auto &slot = merged[e.first];
				slot.first += e.second;
				slot.second = done;
			}
		}
		for (const auto &m : merged)
		{
			if (n++ > 0)
			{
				out += "|";
			}
			out += format("{0}:have={1}:researched={2}", m.first, m.second.first, m.second.second);
		}
		return format("count={0} detail={1}", n, out.empty() ? UString("-") : out);
	}
	if (q == "stores")
	{
		size_t kinds = 0, total = 0, weapons = 0;
		UString top;
		for (const auto &b : state.player_bases)
		{
			if (!b.second)
			{
				continue;
			}
			for (const auto &e : b.second->inventoryAgentEquipment)
			{
				if (e.second == 0)
				{
					continue;
				}
				kinds++;
				total += e.second;
				// Weapons specifically: applying an equipment template strips an agent and
				// re-equips from stores, so doing it with no weapons in stock disarms people
				// instead of arming them.
				const auto type = StateRef<AEquipmentType>{&state, e.first};
				if (type && type->type == AEquipmentType::Type::Weapon)
				{
					weapons += e.second;
				}
				if (kinds <= 8)
				{
					top += (top.empty() ? "" : "|") + format("{0}x{1}", e.first, e.second);
				}
			}
		}
		// Vehicle equipment produced by workshops lands in inventoryVehicleEquipment.
		UString vehTop;
		size_t vehKinds = 0, vehTotal = 0;
		for (const auto &b : state.player_bases)
		{
			if (!b.second)
			{
				continue;
			}
			for (const auto &e : b.second->inventoryVehicleEquipment)
			{
				if (e.second == 0)
				{
					continue;
				}
				vehKinds++;
				vehTotal += e.second;
				if (vehKinds <= 8)
				{
					vehTop += (vehTop.empty() ? "" : "|") + format("{0}x{1}", e.first, e.second);
				}
			}
		}
		return format("agent_equipment_kinds={0} agent_equipment_total={1} weapons={2} "
		              "vehicle_kinds={3} vehicle_total={4} vehicle_top={5} top={6}",
		              kinds, total, weapons, vehKinds, vehTotal,
		              vehTop.empty() ? UString("-") : vehTop, top.empty() ? UString("-") : top);
	}
	if (q == "crashes")
	{
		const auto aliens = state.getAliens();
		UString out;
		int n = 0;
		for (const auto &v : state.vehicles)
		{
			const auto &vehicle = v.second;
			if (!vehicle || !vehicle->owner || vehicle->owner.id != aliens.id || !vehicle->crashed)
			{
				continue;
			}
			n++;
			// Report the craft type and whether recovering it costs a battle. A wreck whose type
			// has no battle_map is recovered unmanned and unlocks only its own type's research.
			// The alien-craft systems need a won crash-site battle.
			out += (out.empty() ? "" : "|") +
			       format("{0}:type={1},battle={2},tile={3},here={4},falling={5},sliding={6},"
			              "pos={7},{8},{9}",
			              v.first, vehicle->type ? vehicle->type.id : UString("-"),
			              (vehicle->type && vehicle->type->battle_map) ? 1 : 0,
			              vehicle->tileObject ? 1 : 0, vehicle->city == state.current_city ? 1 : 0,
			              vehicle->falling ? 1 : 0, vehicle->sliding ? 1 : 0,
			              (int)vehicle->getPosition().x, (int)vehicle->getPosition().y,
			              (int)vehicle->getPosition().z);
		}
		return format("crashes={0} detail={1}", n, out.empty() ? UString("-") : out);
	}
	if (q == "vehicles")
	{
		return describeVehicles(state);
	}
	// Our craft and the UFOs in the air over the city being shown, as the map shows them.
	if (q == "airspace")
	{
		UString mine, ufos;
		for (const auto &v : state.vehicles)
		{
			const auto &craft = v.second;
			if (!craft || !craft->tileObject || craft->city != state.current_city ||
			    craft->crashed || craft->type->isGround())
			{
				continue;
			}
			const bool own = craft->owner == state.getPlayer();
			if (!own && craft->owner != state.getAliens())
			{
				continue;
			}
			const Vec3<int> at = craft->getPosition();
			UString target = "-";
			if (!craft->missions.empty() && craft->missions.front().targetVehicle)
			{
				target = craft->missions.front().targetVehicle.id;
			}
			auto &out = own ? mine : ufos;
			out += format("{0}{1}:{2}:{3},{4},{5}:hp={6}/{7}:shield={8}:speed={9}:target={10}:"
			              "crash={11}",
			              out.empty() ? "" : "|", v.first, craft->type.id, at.x, at.y, at.z,
			              craft->getHealth(), craft->getMaxHealth(), craft->getShield(),
			              (int)craft->getSpeed(), target, craft->type->crash_health);
		}
		return format("mine={0} ufos={1}", mine.empty() ? UString("-") : mine,
		              ufos.empty() ? UString("-") : ufos);
	}
	// Performance diagnosis: how many vehicles the world holds, and whose. Every one is updated
	// every tick, so unbounded growth is CPU and memory the game never gives back.
	if (q == "vehicle_census")
	{
		std::map<UString, int> byOwner;
		int total = 0, dead = 0, crashed = 0, inCity = 0;
		for (const auto &v : state.vehicles)
		{
			total++;
			const auto &veh = v.second;
			if (!veh)
			{
				continue;
			}
			byOwner[veh->owner ? veh->owner.id : UString("none")]++;
			dead += veh->isDead() ? 1 : 0;
			crashed += veh->crashed ? 1 : 0;
			inCity += veh->city == state.current_city && veh->tileObject ? 1 : 0;
		}
		UString owners;
		for (const auto &o : byOwner)
		{
			owners += format("{0}{1}={2}", owners.empty() ? "" : "|", o.first, o.second);
		}
		extern uint64_t cityPathCalls, cityPathIterations, cityPathFailures, cityPathCacheHits;
		return format("total={0} dead={1} crashed={2} on_map={3} route_calls={4} "
		              "route_cache_hits={5} route_iterations={6} route_failures={7} sim_steps={8} "
		              "owners={9}",
		              total, dead, crashed, inCity, cityPathCalls, cityPathCacheHits,
		              cityPathIterations, cityPathFailures, fw().getFrameNumber(),
		              owners.empty() ? UString("-") : owners);
	}
	if (q == "agents")
	{
		return describeAgents(state);
	}
	if (q == "turbo")
	{
		return describeTurbo(state);
	}
	if (q == "battle")
	{
		return describeBattle(state);
	}
	if (q == "stage")
	{
		return describeStage(state);
	}
	if (q == "all")
	{
		return describeTime(state) + " " + describeFunds(state) + " " + describeBases(state) + " " +
		       describeResearch(state) + " " + describeOrgs(state) + " " + describeVehicles(state) +
		       " " + describeAgents(state) + " " + describeTurbo(state) + " " +
		       describeStage(state);
	}
	return "";
}

namespace
{
// FNV-1a over the exact bytes, so a float that differs in its last bit shows up.
struct TraceHash
{
	uint64_t value = 14695981039346656037ull;

	void bytes(const void *data, size_t size)
	{
		for (size_t i = 0; i < size; i++)
		{
			value = (value ^ static_cast<const uint8_t *>(data)[i]) * 1099511628211ull;
		}
	}
	template <typename T> void number(T v) { bytes(&v, sizeof(v)); }
	template <typename T> void vector(const T &v)
	{
		number(v.x);
		number(v.y);
		number(v.z);
	}
	void text(const UString &s)
	{
		number(s.size());
		bytes(s.data(), s.size());
	}
};

void hashEquipment(TraceHash &h, const AEquipment &e)
{
	h.text(e.type.id);
	h.text(e.payloadType.id);
	h.vector(Vec3<int>{e.equippedPosition.x, e.equippedPosition.y,
	                   static_cast<int>(e.equippedSlotType)});
	h.number(e.ammo);
	h.number(e.armor);
	h.number(e.primed);
	h.number(e.activated);
	h.number(e.triggerDelay);
	h.number(e.readyToFire);
	h.number(e.weapon_fire_ticks_remaining);
	h.number(static_cast<int>(e.aimingMode));
	h.number(e.inUse);
}
} // namespace

UString traceCityStep(const GameState &state)
{
	TraceHash hash;
	const auto number = [&hash](auto value) { hash.number(value); };
	const auto vector = [&hash](const auto &v) { hash.vector(v); };
	const auto text = [&hash](const UString &s) { hash.text(s); };

	UString owned;
	const auto player = state.getPlayer();
	for (const auto &[id, v] : state.vehicles)
	{
		text(id);
		text(v->type.id);
		text(v->owner.id);
		text(v->city.id);
		text(v->currentBuilding.id);
		vector(v->position);
		vector(v->goalPosition);
		vector(v->velocity);
		number(v->facing);
		number(v->goalFacing);
		number(v->health);
		number(v->shield);
		number(v->crashed);
		number(v->falling);
		number(v->goalWaypoints.size());
		for (const auto &waypoint : v->goalWaypoints)
		{
			vector(waypoint);
		}
		UString gear;
		for (const auto &e : v->equipment)
		{
			text(e->type.id);
			number(e->equippedPosition.x);
			number(e->equippedPosition.y);
			number(e->ammo);
			gear += format("{0}{1}@{2},{3}:{4}", gear.empty() ? "" : "+", e->type.id,
			               e->equippedPosition.x, e->equippedPosition.y, e->ammo);
		}
		number(v->missions.size());
		for (const auto &m : v->missions)
		{
			number(static_cast<int>(m.type));
			vector(m.targetLocation);
			number(m.currentPlannedPath.size());
			for (const auto &step : m.currentPlannedPath)
			{
				vector(step);
			}
		}
		if (v->owner != player)
		{
			continue;
		}
		UString mission = "none";
		if (!v->missions.empty())
		{
			const auto &m = v->missions.front();
			mission = format("{0}>{1},{2},{3}/{4}", static_cast<int>(m.type), m.targetLocation.x,
			                 m.targetLocation.y, m.targetLocation.z, m.currentPlannedPath.size());
		}
		owned += format(" {0}={1},{2},{3};facing={4};health={5};mission={6};gear={7}", id,
		                v->position.x, v->position.y, v->position.z, v->facing, v->health, mission,
		                gear.empty() ? UString("-") : gear);
	}
	uint64_t rng[2];
	state.rng.getState(rng);
	return format("tick={0} rng={1},{2} vehicles={3} hash={4}{5}", state.gameTime.getTicks(),
	              rng[0], rng[1], state.vehicles.size(), hash.value, owned);
}

UString traceBattleStep(const GameState &state)
{
	const auto &battle = *state.current_battle;
	TraceHash units, shots, hazards, doors, items, parts, vision, flow;
	UString owned;
	for (const auto &[id, u] : battle.units)
	{
		auto &h = units;
		const auto &stats = u->agent->modified_stats;
		h.text(id);
		h.text(u->agent.id);
		h.text(u->owner.id);
		h.vector(u->position);
		h.vector(u->goalPosition);
		h.vector(u->velocity);
		h.vector(Vec3<int>{u->facing.x, u->facing.y, 0});
		h.vector(Vec3<int>{u->goalFacing.x, u->goalFacing.y, 0});
		h.number(static_cast<int>(u->current_body_state));
		h.number(static_cast<int>(u->target_body_state));
		h.number(u->body_animation_ticks_remaining);
		h.number(static_cast<int>(u->current_hand_state));
		h.number(static_cast<int>(u->target_hand_state));
		h.number(u->hand_animation_ticks_remaining);
		h.number(u->firing_animation_ticks_remaining);
		h.number(u->residual_aiming_ticks_remaining);
		h.number(static_cast<int>(u->current_movement_state));
		h.number(u->movement_ticks_passed);
		h.number(u->turning_animation_ticks_remaining);
		h.number(u->falling);
		h.number(u->retreated);
		h.number(u->destroyed);
		h.number(static_cast<int>(u->weaponStatus));
		h.number(static_cast<int>(u->targetingMode));
		h.vector(u->targetTile);
		h.text(u->targetUnit.id);
		h.number(static_cast<int>(u->psiStatus));
		h.number(static_cast<int>(u->moraleState));
		h.number(u->stunDamage);
		h.number(u->cloaked);
		h.number(u->fireIntensity);
		h.number(u->enzymeDebuffIntensity);
		for (const auto &[part, wounds] : u->fatalWounds)
		{
			h.number(static_cast<int>(part));
			h.number(wounds);
		}
		h.number(stats.health);
		h.number(stats.time_units);
		h.number(stats.stamina);
		h.number(stats.morale);
		h.number(stats.psi_energy);
		UString gear;
		for (const auto &e : u->agent->equipment)
		{
			hashEquipment(h, *e);
			gear += format("{0}{1}@{2},{3}:{4}", gear.empty() ? "" : "+", e->type.id,
			               e->equippedPosition.x, e->equippedPosition.y, e->ammo);
		}
		h.number(u->missions.size());
		UString mission = "none";
		for (const auto &m : u->missions)
		{
			h.number(static_cast<int>(m->type));
			h.vector(m->targetLocation);
			h.vector(Vec3<int>{m->targetFacing.x, m->targetFacing.y, 0});
			h.number(m->currentPlannedPath.size());
			for (const auto &step : m->currentPlannedPath)
			{
				h.vector(step);
			}
			if (mission == "none")
			{
				mission =
				    format("{0}>{1},{2},{3}/{4}", static_cast<int>(m->type), m->targetLocation.x,
				           m->targetLocation.y, m->targetLocation.z, m->currentPlannedPath.size());
			}
		}
		vision.text(id);
		vision.number(u->visibleUnits.size());
		for (const auto &seen : u->visibleUnits)
		{
			vision.text(seen.id);
		}
		if (u->owner != battle.currentPlayer)
		{
			continue;
		}
		owned += format(
		    " {0}={1},{2},{3};facing={4},{5};body={6};health={7};tu={8};stamina={9};mission={10};"
		    "gear={11}",
		    id, u->position.x, u->position.y, u->position.z, u->facing.x, u->facing.y,
		    static_cast<int>(u->current_body_state), stats.health, stats.time_units, stats.stamina,
		    mission, gear.empty() ? UString("-") : gear);
	}
	// These sets are ordered by address, which means nothing between two runs. Adding up a
	// hash per member compares what is in them and not the order.
	uint64_t shotSum = 0, hazardSum = 0, blastSum = 0;
	for (const auto &p : battle.projectiles)
	{
		TraceHash h;
		h.vector(p->position);
		h.vector(p->velocity);
		h.vector(p->targetPosition);
		h.number(p->age);
		h.number(p->damage);
		h.number(p->delay_ticks_remaining);
		h.text(p->firerUnit.id);
		h.text(p->trackedUnit.id);
		h.text(p->damageType.id);
		shotSum += h.value;
	}
	shots.number(shotSum);
	for (const auto &z : battle.hazards)
	{
		TraceHash h;
		h.vector(z->position);
		h.text(z->damageType.id);
		h.number(z->value);
		h.number(z->frame);
		h.number(z->ticksUntilVisible);
		hazardSum += h.value;
	}
	hazards.number(hazardSum);
	for (const auto &e : battle.explosions)
	{
		TraceHash h;
		h.vector(e->position);
		h.number(e->power);
		h.number(e->ticksUntilExpansion);
		h.number(e->locationsVisited.size());
		blastSum += h.value;
	}
	shots.number(blastSum);
	for (const auto &d : battle.doodads)
	{
		shots.text(d->type.id);
		shots.vector(d->position);
		shots.number(d->age);
	}
	for (const auto &[id, d] : battle.doors)
	{
		doors.text(id);
		doors.number(d->operational);
		doors.number(d->open);
		doors.number(d->openTicksRemaining);
		doors.number(d->animationTicksRemaining);
	}
	for (const auto &i : battle.items)
	{
		items.vector(i->position);
		items.vector(i->velocity);
		items.number(i->falling);
		hashEquipment(items, *i->item);
	}
	for (const auto &m : battle.map_parts)
	{
		parts.text(m->type.id);
		parts.vector(m->position);
		parts.number(m->damaged);
		parts.number(m->destroyed);
		parts.number(m->falling);
		parts.number(m->fallingSpeed);
		parts.number(m->ticksUntilCollapse);
	}
	for (const auto &[org, tiles] : battle.visibleTiles)
	{
		vision.text(org.id);
		for (const bool seen : tiles)
		{
			vision.number(seen);
		}
	}
	for (const auto &[org, seen] : battle.visibleUnits)
	{
		vision.text(org.id);
		for (const auto &u : seen)
		{
			vision.text(u.id);
		}
	}
	flow.number(battle.ticksWithoutAction);
	flow.number(battle.turnEndAllowed);
	flow.number(battle.missionEndTimer);
	flow.number(battle.ticksUntilNextReinforcement);
	flow.number(battle.score.combatRating);
	flow.number(battle.score.casualtyPenalty);
	flow.number(battle.score.friendlyFire);
	flow.number(battle.score.equipmentLost);
	for (const auto &u : battle.interruptUnits)
	{
		flow.text(u.first.id);
		flow.number(u.second);
	}
	flow.number(state.messages.size());
	uint64_t rng[2];
	state.rng.getState(rng);
	return format("tick={0} rng={1},{2} mode={3} turn={4} side={5} count={6},{7},{8},{9},{10}",
	              state.gameTime.getTicks(), rng[0], rng[1],
	              battle.mode == Battle::Mode::TurnBased ? "tb" : "rt", battle.currentTurn,
	              battle.currentActiveOrganisation.id, battle.units.size(),
	              battle.projectiles.size(), battle.hazards.size(), battle.items.size(),
	              battle.map_parts.size()) +
	       format(" units={0} shots={1} hazards={2} doors={3} items={4} parts={5} vision={6} "
	              "flow={7}",
	              units.value, shots.value, hazards.value, doors.value, items.value, parts.value,
	              vision.value, flow.value) +
	       owned;
}

void registerGameStateIntrospection(const sp<GameState> &state)
{
	std::weak_ptr<GameState> weak = state;
	setHarnessQueryHandler(
	    [weak](const UString &query) -> UString
	    {
		    auto locked = weak.lock();
		    if (!locked)
		    {
			    return "";
		    }
		    return introspectGameState(*locked, query);
	    });
}

} // namespace OpenApoc
