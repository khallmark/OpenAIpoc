// Verifies starting base placement, campaign property and save compatibility.
#include "framework/configfile.h"
#include "framework/framework.h"
#include "framework/options.h"
#include "game/state/city/base.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/facility.h"
#include "game/state/city/startingbaselayout.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/baselayout.h"
#include "game/state/savemanager.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/organisation.h"
#include <algorithm>
#include <cstdlib>
#include <limits>
#include <random>
#include <set>
#include <stdexcept>

namespace OpenApoc
{
namespace
{

void check(bool condition, const char *message)
{
	if (!condition)
	{
		throw std::runtime_error(message);
	}
}

// Use the same seed to compare the standard and customized starts.
sp<GameState> prepare(int difficulty)
{
	auto state = mksp<GameState>();
	state->difficulty = difficulty;
	state->rng.seed(12345);
	state->loadMods();
	state->startGame();
	state->initState();
	return state;
}

using Equipment = std::multiset<UString>;

struct PlayerProperty
{
	std::multiset<std::pair<AgentType::Role, Equipment>> agents;
	std::multiset<std::pair<UString, Equipment>> vehicles;
};

// Compare personnel and equipment without relying on names or generated IDs.
PlayerProperty property(GameState &state)
{
	PlayerProperty result;
	for (const auto &[id, agent] : state.agents)
	{
		if (agent->owner != state.getPlayer())
		{
			continue;
		}
		check(agent->homeBuilding == state.current_base->building, "Agent has wrong home base");
		Equipment equipment;
		for (const auto &item : agent->equipment)
		{
			equipment.insert(item->type.id);
		}
		result.agents.emplace(agent->type->role, std::move(equipment));
	}
	for (const auto &[id, vehicle] : state.vehicles)
	{
		if (vehicle->owner != state.getPlayer())
		{
			continue;
		}
		check(vehicle->homeBuilding == state.current_base->building, "Vehicle has wrong home base");
		Equipment equipment;
		for (const auto &item : vehicle->equipment)
		{
			equipment.insert(item->type.id);
		}
		result.vehicles.emplace(vehicle->type.id, std::move(equipment));
	}
	return result;
}

// Verify the starting allocation and the links to the campaign's real labs.
void checkFacilities(GameState &state, bool planned)
{
	const auto base = state.current_base;
	check(static_cast<bool>(base), "Missing starting base");
	check(base->building->base == base && base->building->owner == state.getPlayer(),
	      "Wrong building ownership or base link");
	std::map<UString, unsigned> counts;
	std::set<UString> labs;
	for (const auto &facility : base->facilities)
	{
		++counts[facility->type.id];
		check(facility->buildTime == 0, "Starting facility must already be built");
		switch (facility->type->capacityType)
		{
			case FacilityType::Capacity::Chemistry:
				check(facility->lab && facility->lab->type == ResearchTopic::Type::BioChem,
				      "Incorrect biochemistry lab");
				break;
			case FacilityType::Capacity::Physics:
				check(facility->lab && facility->lab->type == ResearchTopic::Type::Physics,
				      "Incorrect physics lab");
				break;
			case FacilityType::Capacity::Workshop:
				check(facility->lab && facility->lab->type == ResearchTopic::Type::Engineering,
				      "Incorrect workshop");
				break;
			default:
				check(!facility->lab, "Unexpected lab reference");
				break;
		}
		if (facility->lab)
		{
			check(labs.insert(facility->lab.id).second, "Duplicate lab reference");
		}
	}
	auto expected = state.initial_facilities;
	++expected[Base::ACCESS_LIFT_ID];
	check(counts == expected, "Starting facility counts differ");
	// The upstream retry path may leave labs from unsuccessful layouts.
	if (planned)
	{
		check(labs.size() == state.research.labs.size(), "Unused lab in planned campaign");
	}
	auto lift = base->getFacility(base->building->base_layout->baseLift);
	check(lift && lift->type.id == Base::ACCESS_LIFT_ID, "Original access lift is missing");
}

// Confirm that ordinary construction after startup keeps its costs and delays.
void checkConstruction(GameState &state)
{
	StateRef<FacilityType> type{&state, "FACILITYTYPE_LIVING_QUARTERS"};
	auto base = state.current_base;
	for (int x = 0; x < Base::SIZE; ++x)
	{
		for (int y = 0; y < Base::SIZE; ++y)
		{
			if (base->canBuildFacility(type, {x, y}) != Base::BuildError::NoError)
			{
				continue;
			}
			const auto balance = state.getPlayer()->balance;
			base->buildFacility(state, type, {x, y});
			check(state.getPlayer()->balance == balance - type->buildCost,
			      "Later construction did not charge the normal price");
			check(base->getFacility({x, y})->buildTime == type->buildTime && type->buildTime > 0,
			      "Later construction did not use the normal build time");
			return;
		}
	}
	throw std::runtime_error("No free tile to test later construction");
}

// UFO2P.EXE file 0xCB914: six small and four large labs or workshops, and never the last credit
void checkConstructionLimits(GameState &state)
{
	auto base = state.current_base;
	const auto facilities = base->facilities;
	const auto balance = state.getPlayer()->balance;
	const char *small[] = {"FACILITYTYPE_BIOCHEMISTRY_LAB", "FACILITYTYPE_QUANTUM_PHYSICS_LAB",
	                       "FACILITYTYPE_WORKSHOP"};
	const char *large[] = {"FACILITYTYPE_ADVANCED_BIOCHEMISTRY_LAB",
	                       "FACILITYTYPE_ADVANCED_QUANTUM_PHYSICS_LAB",
	                       "FACILITYTYPE_ADVANCED_WORKSHOP"};
	const auto build = [&](const char *id)
	{
		const StateRef<FacilityType> type{&state, id};
		auto result = Base::BuildError::Occupied;
		for (int i = 0; i < Base::SIZE * Base::SIZE; i++)
		{
			const auto error = base->canBuildFacility(type, {i % Base::SIZE, i / Base::SIZE});
			if (error != Base::BuildError::Occupied && error != Base::BuildError::OutOfBounds)
			{
				result = error;
			}
		}
		return result;
	};
	const auto fill = [&](const auto &ids, int count)
	{
		// Out of the way, so that only the number of labs matters
		base->facilities.clear();
		for (int i = 0; i < count; i++)
		{
			auto lab = mksp<Facility>(StateRef<FacilityType>{&state, ids[i % 3]});
			lab->pos = {-8, -8};
			base->facilities.push_back(lab);
		}
	};
	state.getPlayer()->balance = 1000000;
	fill(small, 5);
	check(build(small[2]) == Base::BuildError::NoError, "A sixth small lab was refused");
	fill(small, 6);
	check(build(small[0]) == Base::BuildError::TooManyLabs, "A seventh small lab was allowed");
	check(build(large[0]) == Base::BuildError::NoError, "Small labs count against large ones");
	check(build("FACILITYTYPE_LIVING_QUARTERS") == Base::BuildError::NoError,
	      "The lab limit stops other construction");
	fill(large, 3);
	check(build(large[1]) == Base::BuildError::NoError, "A fourth large lab was refused");
	fill(large, 4);
	check(build(large[2]) == Base::BuildError::TooManyLabs, "A fifth large lab was allowed");

	const StateRef<FacilityType> quarters{&state, "FACILITYTYPE_LIVING_QUARTERS"};
	state.getPlayer()->balance = quarters->buildCost;
	check(build("FACILITYTYPE_LIVING_QUARTERS") == Base::BuildError::NoMoney,
	      "Construction took the last credit");
	state.getPlayer()->balance = quarters->buildCost + 1;
	check(build("FACILITYTYPE_LIVING_QUARTERS") == Base::BuildError::NoError,
	      "Construction with one credit left was refused");
	base->facilities = facilities;
	state.getPlayer()->balance = balance;
}

// UFO2P.EXE file 0xF0140: ammunition is worth nothing, and damage lowers the price of the hull only
void checkCraftSale(GameState &state)
{
	const auto found = std::find_if(state.vehicles.begin(), state.vehicles.end(), [](const auto &v)
	                                { return v.second->type.id == "VEHICLETYPE_STORMDOG"; });
	check(found != state.vehicles.end(), "No starting Stormdog");
	auto &craft = *found->second;
	check(craft.getResaleValue(state) == 6000, "A new Stormdog sells for the wrong price");

	int gear = 0;
	for (const auto &e : craft.equipment)
	{
		gear += state.economy[e->type.id].currentPrice;
	}
	check(gear > 0 && gear < 6000, "The Stormdog has no equipment to price");
	const auto health = craft.health;
	craft.health = craft.getMaxHealth() / 2;
	check(craft.getResaleValue(state) == gear + (6000 - gear) * craft.health / craft.getMaxHealth(),
	      "A damaged Stormdog sells for the wrong price");
	craft.health = health;
}

// UFO2P.EXE files 0xCE5A8 (hourly) and 0xCE6FC (midnight)
void checkTraining(GameState &state)
{
	const auto home = state.current_base->building;
	std::vector<sp<Agent>> squad;
	for (const auto &[id, agent] : state.agents)
	{
		if (agent->owner == state.getPlayer() && agent->type->role == AgentType::Role::Soldier)
		{
			squad.push_back(agent);
			agent->trainingAssignment = TrainingAssignment::None;
		}
	}
	const auto facilities = state.current_base->facilities;
	for (const auto *id : {"FACILITYTYPE_TRAINING_AREA", "FACILITYTYPE_MEDICAL_BAY"})
	{
		auto facility = mksp<Facility>(StateRef<FacilityType>{&state, id});
		facility->buildTime = 0;
		state.current_base->facilities.push_back(facility);
	}
	const auto rooms = state.current_base->getCapacityTotal(FacilityType::Capacity::Training);
	check(rooms >= 10 && squad.size() >= 2, "Nowhere or nobody to train");
	auto &trainee = *squad[0];
	auto &wounded = *squad[1];
	for (auto *a : {&trainee, &wounded})
	{
		a->currentVehicle = nullptr;
		a->currentBuilding = home;
		a->trainingAssignment = TrainingAssignment::Physical;
		a->current_stats.health = a->modified_stats.health = 60;
		a->current_stats.strength = a->current_stats.reactions = 1;
		a->current_stats.accuracy = 96;
		a->current_stats.stamina = 500;
	}
	wounded.modified_stats.health = 30;
	check(state.current_base->getCapacityUsed(state, FacilityType::Capacity::Training) == 1,
	      "The wounded take up room in training");

	const auto hours = [&](int count)
	{
		for (int i = 0; i < count; i++)
		{
			trainee.updateHourly(state);
			wounded.updateHourly(state);
		}
	};
	const int days = 40;
	for (int day = 1; day <= days; day++)
	{
		hours(24);
		check(trainee.current_stats.strength <= day, "Training counted before midnight");
		trainee.updateDaily(state);
		if (day == 1)
		{
			check(wounded.modified_stats.health == 30, "The wounded healed before midnight");
			wounded.updateDaily(state);
			check(wounded.modified_stats.health == 50, "A day in bed is not worth 20 health");
			check(wounded.current_stats.strength == 1, "The wounded trained");
		}
	}
	// One chance a day of nearly 100% for strength, and 75% for 10 stamina
	check(trainee.current_stats.strength > days / 2 && trainee.current_stats.strength <= days + 1,
	      "Training does not give one chance a day");
	check(trainee.current_stats.stamina > 600 && trainee.current_stats.stamina <= 900,
	      "Training gives the wrong stamina");
	check(trainee.current_stats.accuracy == 96, "Training took accuracy over 96");

	// Three hours is not enough for a day's training, but it is kept
	trainee.current_stats.strength = 0;
	hours(3);
	trainee.updateDaily(state);
	check(trainee.current_stats.strength == 0, "Three hours counted as a day's training");
	hours(1);
	trainee.updateDaily(state);
	check(trainee.current_stats.strength == 1, "Training time was lost overnight");

	// Psi skills stop at three times the first value, and at 100
	trainee.initial_stats.psi_attack = trainee.initial_stats.psi_defence = 60;
	trainee.initial_stats.psi_energy = 60;
	trainee.current_stats.psi_attack = trainee.current_stats.psi_defence = 98;
	trainee.current_stats.psi_energy = 99;
	for (int i = 0; i < 100; i++)
	{
		trainee.trainPsi(state);
	}
	check(trainee.current_stats.psi_attack == 100 && trainee.current_stats.psi_defence == 99 &&
	          trainee.current_stats.psi_energy == 100,
	      "Psi training passed its limits");
	state.current_base->facilities = facilities;
}

// UFO2P.EXE files 0x10DAE4 (workshops), 0x10D2DC (staff) and 0xCF104 (repair)
void checkWorkshop(const sp<GameState> &state)
{
	auto &base = *state->current_base;
	auto player = state->getPlayer();
	const auto funds = player->balance;
	const auto facilities = base.facilities;
	const auto found =
	    std::find_if(base.facilities.begin(), base.facilities.end(), [](const auto &f)
	                 { return f->lab && f->lab->type == ResearchTopic::Type::Engineering; });
	check(found != base.facilities.end(), "No starting workshop");
	StateRef<Lab> lab = (*found)->lab;

	std::vector<StateRef<Agent>> engineers;
	for (int i = 0; i < 10; i++)
	{
		auto agent = state->agent_generator.createAgent(*state, player, AgentType::Role::Engineer);
		agent->homeBuilding = agent->currentBuilding = base.building;
		agent->current_stats.engineering_skill = 100;
		agent->current_stats.health = agent->modified_stats.health = 50;
		engineers.push_back(agent);
	}
	const UString topicId = "RESEARCH_TEST_WORKSHOP";
	auto topic = mksp<ResearchTopic>();
	topic->type = ResearchTopic::Type::Engineering;
	topic->item_type = ResearchTopic::ItemType::VehicleEquipment;
	topic->cost = 1000;
	state->research.topics[topicId] = topic;
	for (const auto &e : base.inventoryVehicleEquipment)
	{
		if (StateRef<VEquipmentType>{state.get(), e.first}->store_space > 0)
		{
			topic->itemId = e.first;
		}
	}
	check(!topic->itemId.empty(), "No equipment to make");
	auto &stock = base.inventoryVehicleEquipment[topic->itemId];
	const auto stockBefore = stock;
	const int space = StateRef<VEquipmentType>{state.get(), topic->itemId}->store_space;

	UString wrong;
	const auto expect = [&](const UString &what, int got, int wanted)
	{
		if (got != wanted)
		{
			wrong += format("{0}: {1}, not {2}. ", what, got, wanted);
		}
	};
	// Starts an order and works on it, then gives the number of items made
	const auto work = [&](int staff, unsigned manHours, int quantity, int hours)
	{
		stock = 0;
		lab->assigned_agents = {engineers.begin(), engineers.begin() + staff};
		topic->man_hours = manHours;
		Lab::setResearch(lab, {state.get(), topicId}, state);
		Lab::setQuantity(lab, quantity);
		for (int i = 0; i < hours; i++)
		{
			Lab::update(TICKS_PER_HOUR, lab, state);
		}
		return static_cast<int>(stock);
	};
	const auto cancel = [&]() { Lab::setResearch(lab, {state.get(), ""}, state); };

	player->balance = 100000;
	expect("5 engineers made", work(5, 400, 50, 3), 3);
	cancel();
	expect("10 engineers made", work(10, 400, 50, 3), 7);
	expect("money left", player->balance, 100000 - 12 * 1000);
	cancel();
	engineers[0]->modified_stats.health = 49;
	expect("with one injured, 10 engineers made", work(10, 1000, 50, 9), 8);
	cancel();
	engineers[0]->modified_stats.health = 50;

	// The price comes back only before anything is done
	player->balance = 100000;
	work(5, 500, 2, 0);
	cancel();
	expect("money after an order that never began", player->balance, 100000);
	expect("made before cancelling", work(5, 500, 2, 1), 1);
	cancel();
	expect("money after an order that began", player->balance, 98000);

	// The last thousand does not pay for another item
	player->balance = 2000;
	expect("made with money for two", work(5, 500, 2, 2), 1);
	expect("money left after two", player->balance, 1000);
	expect("orders still open", (bool)lab->current_project, 0);

	// Full stores keep what was made and stop the next one
	player->balance = 100000;
	Lab::setResearch(lab, {state.get(), topicId}, state);
	Lab::setQuantity(lab, 2);
	stock = 0;
	while (base.getCapacityUsed(*state, FacilityType::Capacity::Stores) + space <=
	       base.getCapacityTotal(FacilityType::Capacity::Stores))
	{
		stock++;
	}
	const int full = stock;
	Lab::update(TICKS_PER_HOUR, lab, state);
	Lab::update(TICKS_PER_HOUR, lab, state);
	expect("stock in full stores", stock, full + 1);
	expect("orders still open with full stores", (bool)lab->current_project, 0);

	// Two repair bays mend one craft no faster than one, and five craft share evenly
	std::vector<sp<Vehicle>> craft;
	std::map<sp<Vehicle>, int> healthBefore;
	for (int i = 0; i < 5; i++)
	{
		auto v = base.building->city->placeVehicle(
		    *state, {state.get(), "VEHICLETYPE_PHOENIX_HOVERCAR"}, player, base.building);
		v->homeBuilding = base.building;
		craft.push_back(v);
	}
	for (auto v : base.building->currentVehicles)
	{
		healthBefore[v] = v->health;
		v->health = v->getMaxHealth();
	}
	base.facilities.clear();
	const auto addBay = [&]()
	{
		auto bay =
		    mksp<Facility>(StateRef<FacilityType>{state.get(), "FACILITYTYPE_VEHICLE_REPAIR_BAY"});
		bay->buildTime = 0;
		base.facilities.push_back(bay);
	};
	addBay();
	expect("points in a repair bay", base.getCapacityTotal(FacilityType::Capacity::Repair), 12);
	for (auto &v : craft)
	{
		v->health = 1;
	}
	base.building->city->repairVehicles(*state);
	for (auto &v : craft)
	{
		expect("health of one of five", v->health, 3);
		v->health = v->getMaxHealth();
	}
	addBay();
	craft[0]->health = 1;
	base.building->city->repairVehicles(*state);
	expect("health with two bays", craft[0]->health, 13);

	for (auto &[v, health] : healthBefore)
	{
		v->health = health;
	}
	for (auto &v : craft)
	{
		v->die(*state, true);
	}
	state->cleanUpDeathNote();
	lab->assigned_agents.clear();
	for (auto &agent : engineers)
	{
		state->agents.erase(agent.id);
	}
	stock = stockBefore;
	state->research.topics.erase(topicId);
	base.facilities = facilities;
	player->balance = funds;
	check(wrong.empty(), wrong.c_str());
}

// A committed layout must support assignment and completion of lab work.
void checkLabWork(const sp<GameState> &state)
{
	for (const auto &[id, lab] : state->research.labs)
	{
		const auto role =
		    lab->type == ResearchTopic::Type::Engineering
		        ? AgentType::Role::Engineer
		        : (lab->type == ResearchTopic::Type::Physics ? AgentType::Role::Physicist
		                                                     : AgentType::Role::BioChemist);
		auto agent = std::find_if(
		    state->agents.begin(), state->agents.end(), [&](const auto &a)
		    { return a.second->owner == state->getPlayer() && a.second->type->role == role; });
		check(agent != state->agents.end(), "Missing starting staff for lab");
		StateRef<Lab> labRef{state.get(), id};
		lab->assigned_agents.emplace_back(state.get(), agent->first);
		agent->second->lab_assigned = labRef;
		auto topic = mksp<ResearchTopic>();
		topic->type = lab->type;
		topic->man_hours = 1;
		topic->score = 7;
		const auto scoreBefore = state->weekScore.researchCompleted;
		const auto totalBefore = state->totalScore.researchCompleted;
		const auto topicId = "RESEARCH_TEST_STARTING_" + id;
		state->research.topics[topicId] = topic;
		if (lab->type == ResearchTopic::Type::Engineering)
		{
			auto &inventory = state->current_base->inventoryVehicleEquipment;
			check(!inventory.empty(), "No equipment type to use for test manufacture");
			auto item = inventory.begin();
			topic->itemId = item->first;
			const auto quantity = item->second;
			Lab::setResearch(labRef, {state.get(), topicId}, state);
			Lab::update(TICKS_PER_HOUR, labRef, state);
			check(item->second == quantity + 1, "Starting workshop did not manufacture an item");
		}
		else
		{
			Lab::setResearch(labRef, {state.get(), topicId}, state);
			Lab::update(TICKS_PER_HOUR, labRef, state);
			check(topic->isComplete(), "Starting lab did not complete research");
			// UFO2P.EXE file 0x10D5B0 scores the topic as it completes, whatever screen is open.
			check(state->weekScore.researchCompleted == scoreBefore + 7 &&
			          state->totalScore.researchCompleted == totalBefore + 7,
			      "Completed research did not score");
		}
	}
}

// Round-trip a customized base through the existing campaign save format.
void checkSave(const sp<GameState> &state)
{
	const UString name = "Test Custom Starting Base";
	SaveManager saves;
	check(saves.newSaveGame(name, state), "Saving custom campaign failed");
	auto metadata = saves.getSaveGameIfExists(name);
	check(metadata.has_value(), "Custom campaign save is absent");
	auto restored = mksp<GameState>();
	auto failed = mksp<bool>(false);
	saves.loadGame(*metadata, restored, failed).get();
	check(!*failed, "The save must load");
	check(restored->current_base &&
	          state->current_base->building.id == restored->current_base->building.id,
	      "Restored campaign has the wrong starting site");
	check(restored->getPlayer()->balance == state->getPlayer()->balance &&
	          restored->gameTime.getTicks() == state->gameTime.getTicks(),
	      "Restored campaign has the wrong balance or time");
	checkFacilities(*restored, true);
	for (const auto &facility : state->current_base->facilities)
	{
		auto savedFacility = restored->current_base->getFacility(facility->pos);
		check(savedFacility && savedFacility->type.id == facility->type.id &&
		          savedFacility->pos == facility->pos && savedFacility->lab.id == facility->lab.id,
		      "A placed facility changed after loading");
	}
	check(saves.deleteGame(mksp<SaveMetadata>(*metadata)), "Unable to clean up test save");
}

void checkUnplaceable()
{
	GameState state;
	auto lift = mksp<FacilityType>();
	lift->size = 1;
	lift->fixed = true;
	state.facility_types[Base::ACCESS_LIFT_ID] = lift;
	const UString roomId = "FACILITYTYPE_TEST";
	auto room = mksp<FacilityType>();
	room->size = 2;
	state.facility_types[roomId] = room;
	state.initial_facilities[roomId] = 1;
	BaseLayout rules;
	rules.baseCorridors.emplace(0, 0, 8, 1);
	StartingBaseLayout layout(state, rules);
	check(layout.isValid() && !layout.autoPlace() && !layout.complete(),
	      "An unplaceable room was accepted");

	state.initial_facilities[roomId] = std::numeric_limits<unsigned>::max();
	StartingBaseLayout tooMany(state, rules);
	check(!tooMany.isValid() && !tooMany.autoPlace() && !tooMany.complete(),
	      "Excessive room count overflowed the available area");
	rules.baseCorridors.clear();
	StartingBaseLayout missingLift(state, rules);
	check(!missingLift.isValid() && !missingLift.autoPlace(),
	      "A lift outside the available grid was accepted");
	check(state.research.labs.empty(), "An impossible layout created labs");
}

StartingBasePlan placedRooms(const GameState &state)
{
	StartingBasePlan plan;
	for (const auto &room : state.current_base->facilities)
	{
		plan.emplace_back(room->type.id, room->pos);
	}
	return plan;
}

void checkSiteData()
{
	auto state = prepare(0);
	const auto original = state->getStartingBaseBuildings();
	check(!original.empty(), "No buildings to test");
	auto city = state->cities.at("CITYMAP_HUMAN");
	const UString newId = Building::getPrefix() + "TEST_START_SITE";
	auto extra = mksp<Building>();
	extra->name = original.front()->name;
	extra->base_layout = original.front()->base_layout;
	extra->city = original.front()->city;
	extra->owner = original.front()->owner;
	// The initCity-derived members: a real building gets these from its
	// own exit scenery, which this synthetic one does not have.
	extra->crewQuarters = original.front()->crewQuarters;
	extra->carEntranceLocation = original.front()->carEntranceLocation;
	extra->landingPadLocations = original.front()->landingPadLocations;
	city->buildings.emplace_back(state.get(), newId);
	state->buildings[newId] = extra;
	auto eligible = state->getStartingBaseBuildings();
	check(eligible.size() == original.size() + 1, "New modded building missing");
	extra->initialInfiltration = true;
	check(state->getStartingBaseBuildings().size() == original.size(),
	      "A building with initial infiltration was listed");
	extra->initialInfiltration = false;
	check(state->fillPlayerStartingProperty(newId) && state->current_base->building.id == newId,
	      "A building sharing another site's name was not selected by ID");
}

void checkManualPlan(GameState &state, const StateRef<Building> &building,
                     const StartingBasePlan &solution)
{
	const auto ticks = state.gameTime.getTicks();
	const auto rng = state.rng;
	const auto money = state.getPlayer()->balance;
	const auto agents = state.agents.size();
	const auto vehicles = state.vehicles.size();
	const auto labs = state.research.labs.size();
	StartingBaseLayout layout(state, *building->base_layout);
	check(!layout.complete(), "Reset left a completed layout");
	check(layout.remove(building->base_layout->baseLift).empty(), "Access lift was removable");
	check(!layout.place("FACILITYTYPE_UNKNOWN", {0, 0}), "Unknown facility ID was accepted");
	for (const auto &[id, pos] : solution)
	{
		check(!layout.place(id, {-1, 0}), "Negative position was accepted");
		check(!layout.place(id, {std::numeric_limits<int>::max(), 0}),
		      "Overflowing position was accepted");
		check(!layout.place(id, building->base_layout->baseLift), "Overlapping room accepted");
		check(layout.place(id, pos), "A valid manual placement was rejected");
	}
	const auto &[id, pos] = solution.front();
	check(layout.complete(), "Manual plan did not complete");
	check(!layout.place(id, pos), "A depleted allocation allowed another room");
	check(layout.remove(pos) == id && !layout.complete(), "Remove did not return a room");
	check(layout.remove(pos).empty(), "A second removal returned another room");
	check(!state.fillPlayerStartingProperty(building.id, &layout.getPlan()),
	      "An incomplete plan began the campaign");
	check(layout.place(id, pos) && layout.complete(), "Could not replace the removed room");
	auto invalid = layout.getPlan();
	invalid.back().second = building->base_layout->baseLift;
	check(!state.fillPlayerStartingProperty(building.id, &invalid),
	      "A plan intersecting the lift began the campaign");
	invalid.back().first = "FACILITYTYPE_UNKNOWN";
	check(!state.fillPlayerStartingProperty(building.id, &invalid),
	      "A plan with an unknown facility began the campaign");
	layout.reset();
	check(!layout.complete() && layout.getPlan().empty(), "Reset did not clear the plan");
	check(state.player_bases.empty() && state.agents.size() == agents &&
	          state.vehicles.size() == vehicles && state.research.labs.size() == labs &&
	          state.gameTime.getTicks() == ticks && state.getPlayer()->balance == money &&
	          state.rng == rng,
	      "Editing, cancellation or validation mutated campaign property");
}

void checkNewGameFunding(GameState &state, int difficulty)
{
	// UFO2P.EXE (ISO non-4) sets these after its quiet startup passes, at 0x11BC47/0x11BC5D.
	const int balance = 140000 - 10000 * difficulty;
	const int income = 92000 - 3000 * difficulty;
	const auto player = state.getPlayer();
	check(player->balance == balance && player->income == income,
	      "New game changed the difficulty's starting balance or income");
	check(state.fundingAssessment.outcome == FundingAssessment::Outcome::None,
	      "New game assessed funding before the first Monday");

	// Jump to the first Monday without any intervening purchases or roster changes.
	state.gameTime = GameTime(6 * TICKS_PER_DAY);
	state.weekScore.reset();
	state.updateEndOfWeek(false);
	check(state.fundingAssessment.oldIncome == income && player->income == income,
	      "A scoreless first week should pay and retain the starting income");
	// Update these if the default roster, agent_salary, starting rooms or their weeklyCost change.
	const int payroll = 10 * 600 + 15 * 800; // 10 soldiers and 15 technicians
	const int upkeep = 4700;                 // The default base's rooms, including its lift
	check(player->balance == balance + income - payroll - upkeep,
	      "First payment should cover the default payroll and base upkeep exactly once");
}

// UFO2P.EXE (ISO non-4) growth table, file 0x155010: week 1 adds 9 probes and 9 scouts.
void checkNewGameUfos(const GameState &state)
{
	std::map<UString, int> fleet;
	for (const auto &[id, vehicle] : state.vehicles)
	{
		if (vehicle->owner.id == "ORG_ALIEN")
		{
			check(vehicle->city.id == "CITYMAP_ALIEN" && vehicle->tileObject,
			      "Starting UFO is not flying in the Alien Dimension");
			++fleet[vehicle->type.id];
		}
	}
	const std::map<UString, int> expected = {{"VEHICLETYPE_ALIEN_PROBE", 9},
	                                         {"VEHICLETYPE_ALIEN_SCOUT", 9}};
	check(fleet == expected, "New game must start with the UFOs of week 1");
}

void testDifficulty(int difficulty)
{
	auto normal = prepare(difficulty);
	checkNewGameUfos(*normal);
	const auto normalSites = normal->getStartingBaseBuildings();
	check(normalSites.size() > 1, "Too few eligible sites");
	auto rng = normal->rng;
	std::uniform_int_distribution<int> pick(0, normalSites.size() - 1);
	const auto randomSite = normalSites[pick(rng)].id;
	check(normal->fillPlayerStartingProperty(), "Standard new game could not start");
	check(normal->current_base->building.id == randomSite, "Original random site draw changed");
	checkFacilities(*normal, false);
	const auto normalProperty = property(*normal);
	const auto normalPlan = placedRooms(*normal);

	// Each row exercises a dispatch path after loading the same difficulty and mods.
	struct Mode
	{
		bool chooseLocation;
		bool customLayout;
		bool random;
	};
	const Mode modes[] = {{false, true, true},
	                      {true, false, true},
	                      {true, true, true},
	                      {true, false, false},
	                      {true, true, false}};
	for (const auto &mode : modes)
	{
		auto state = prepare(difficulty);
		const auto money = state->getPlayer()->balance;
		const auto candidates = state->getStartingBaseBuildings();
		if (mode.customLayout)
		{
			const auto chosen = mode.random ? state->pickStartingBaseBuilding() : candidates.back();
			if (mode.random)
			{
				check(chosen.id == randomSite && state->rng == rng,
				      "Layout preview used a different random building draw");
			}
			StartingBaseLayout layout(*state, *chosen->base_layout);
			check(layout.autoPlace(), "Auto Layout could not fit the starting facilities");
			const auto solution = layout.getPlan();
			checkManualPlan(*state, chosen, solution);
			check(state->fillPlayerStartingProperty(chosen.id, &solution), "Could not apply plan");
			check(state->current_base->building.id == chosen.id, "Plan used the wrong site");
			for (const auto &[id, pos] : solution)
			{
				const auto room = state->current_base->getFacility(pos);
				check(room && room->type.id == id && room->pos == pos,
				      "Confirmed plan was not built");
			}
		}
		else if (mode.random)
		{
			check(state->fillPlayerStartingProperty(), "Random location could not start");
			check(state->current_base->building.id == randomSite && state->rng == normal->rng &&
			          placedRooms(*state) == normalPlan,
			      "Random without layout diverged from the standard start");
		}
		else
		{
			const auto &chosen = candidates.back();
			check(state->fillPlayerStartingProperty(chosen.id), "Selected site could not start");
			check(state->current_base->building.id == chosen.id, "Wrong selected site");
		}
		checkFacilities(*state, mode.customLayout);
		check(state->getPlayer()->balance == money && money == normal->getPlayer()->balance,
		      "Starting balance changed");
		const auto assigned = property(*state);
		check(assigned.agents == normalProperty.agents &&
		          assigned.vehicles == normalProperty.vehicles,
		      "Custom start changed personnel, transport or equipment");
		const auto base = state->current_base;
		const auto normalBase = normal->current_base;
		check(base->inventoryAgentEquipment == normalBase->inventoryAgentEquipment &&
		          base->inventoryVehicleEquipment == normalBase->inventoryVehicleEquipment &&
		          base->inventoryVehicleAmmo == normalBase->inventoryVehicleAmmo &&
		          base->inventoryBioEquipment == normalBase->inventoryBioEquipment,
		      "Custom start changed base inventory");
		if (difficulty == 0 && mode.chooseLocation && mode.customLayout && !mode.random)
		{
			state->fillOrgStartingProperty();
			checkSave(state);
			checkCraftSale(*state);
			checkConstructionLimits(*state);
			checkTraining(*state);
			checkConstruction(*state);
			checkWorkshop(state);
			checkLabWork(state);
		}
		LogInfo(
		    "Starting base checks passed for difficulty {0}, location {1}, layout {2}, random {3}",
		    difficulty, mode.chooseLocation, mode.customLayout, mode.random);
	}
	checkNewGameFunding(*normal, difficulty);
}

} // namespace
} // namespace OpenApoc

int main(int argc, char **argv)
{
	using namespace OpenApoc;
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}
	try
	{
		Framework framework("OpenApoc", false);
		framework.setupModDataPaths();
		check(!Options::chooseStartingBaseLocation.get() &&
		          !Options::customStartingBaseLayout.get(),
		      "New campaign options must default to off");
		checkUnplaceable();
		checkSiteData();
		for (int difficulty = 0; difficulty < 5; ++difficulty)
		{
			testDifficulty(difficulty);
		}
		return EXIT_SUCCESS;
	}
	catch (const std::exception &e)
	{
		LogError("Starting base test failed: {0}", e.what());
		return EXIT_FAILURE;
	}
}
