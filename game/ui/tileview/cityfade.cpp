#include "game/ui/tileview/cityfade.h"
#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/citymesh.h"
#include <algorithm>
#include <cmath>
#include <glm/common.hpp>
#include <map>
#include <set>

namespace OpenApoc
{
void CityFade::findModels(const CityInput &input)
{
	enum
	{
		None,
		Building,
		Wall,
		Gate,
		Walkway,
		Tube,
		Station,
		Bridge
	};
	std::vector<bool> bridge(10000);
	for (int tile : input.bridges)
		bridge[tile] = true;
	// The city wall runs around half the city. Its gates and towers rise above the rest, and part
	// it.
	std::vector<bool> tall(10000);
	for (int cell = 30000; cell < 100000; cell++)
		if (input.walls[input.layout[cell]])
			tall[cell % 10000] = true;
	// Never the ground, trees or a road on the ground.
	const auto kind = [&](int cell)
	{
		const int part = input.layout[cell];
		if (!part || cell < 10000)
			return None;
		if (part == 209 || part == 210)
			return Walkway;
		if (part >= 72 && part <= 87)
			return Tube;
		// A lift, from its foot to the tubes that it joins.
		if ((part >= 88 && part <= 90) || part == 208)
			return Station;
		if (part == 31 || part == 32 || part == 34 || (part >= 39 && part <= 41))
			return bridge[cell % 10000] && cell >= 20000 ? Bridge : None;
		if (input.walls[part])
			return tall[cell % 10000] ? Gate : Wall;
		if (input.tiles[part].building)
			return Building;
		// The catalogue does not count every part of a building as one: masts, the scaffolds
		// beside it, and entrances, which are roads with the building on top. Pits stay.
		if (!input.closed[part] || part == 13 || part == 177)
			return None;
		const int above = cell < 90000 ? input.layout[cell + 10000] : 0;
		return input.tiles[part].general || input.tiles[above].building ? Building : None;
	};
	models.assign(100000, 0);
	int count = *std::max_element(input.mass.begin(), input.mass.end());
	for (int seed = 0; seed < 100000; seed++)
	{
		const auto type = kind(seed);
		if (type == None || models[seed])
			continue;
		if (const int mass = input.mass[seed % 10000]; mass && type == Building)
		{
			models[seed] = mass;
			continue;
		}
		models[seed] = ++count;
		std::vector<int> found{seed};
		// A building may have a wing outside its lot. As in findMasses, the two lowest storeys do
		// not join anything.
		int owner = 0;
		const auto visit = [&](int cell)
		{
			if (kind(cell) != type)
				return;
			if (const int mass = input.mass[cell % 10000]; mass && type == Building)
			{
				if (cell >= 20000)
					owner = mass;
				return;
			}
			if (models[cell])
				return;
			models[cell] = count;
			found.push_back(cell);
		};
		for (size_t i = 0; i < found.size(); i++)
		{
			const int cell = found[i], x = cell % 100, y = cell / 100 % 100;
			if (type != Station)
			{
				if (x)
					visit(cell - 1);
				if (x < 99)
					visit(cell + 1);
				if (y)
					visit(cell - 100);
				if (y < 99)
					visit(cell + 100);
			}
			if (type == Walkway || type == Bridge)
				continue;
			if (cell >= 10000)
				visit(cell - 10000);
			if (cell < 90000)
				visit(cell + 10000);
		}
		if (owner)
			for (int cell : found)
				models[cell] = owner;
	}
}

void CityFade::update(const CityInput &input, const CityCamera &camera, const Vec3<double> *subject,
                      const std::vector<int> &falling)
{
	// Seconds to fade, to come back, and to wait before that: a gap between two walls would
	// make it flicker.
	constexpr float AWAY = .3f, BACK = .5f, WAIT = .3f;
	constexpr float LEAST = .28f; // how solid a model stays
	constexpr float COVER = .4f;  // and how much several in a row may cover together
	const auto now = std::chrono::steady_clock::now();
	const float dt = std::min(.1f, std::chrono::duration<float>(now - last).count());
	last = now;
	std::map<int, double> blocks;
	size_t row = 1; // the most models on one line
	bool moved = false;
	if (subject)
	{
		if (layout != input.layout)
		{
			// A repair may join an existing model or renumber the ones after it.
			// Carry each fade across by a surviving cell, never by the old number.
			layout = input.layout;
			findModels(input);
			std::set<int> kept;
			for (auto &slot : slots)
				slot.id = 0;
			for (size_t i = 0; i < parts.size(); i++)
				if (parts[i] && models[i] && !slots[parts[i] - 1].id &&
				    kept.insert(models[i]).second)
					slots[parts[i] - 1].id = models[i];
			for (auto &slot : slots)
				if (!slot.id)
					slot = {};
			moved = true;
		}
		// The vehicle and the street around it, so that a model fades before it hides the vehicle.
		// Step by a voxel at most.
		const auto way = camera.toward();
		const auto step = way / std::max({std::abs(way.x), std::abs(way.y), std::abs(way.z)});
		const double yaw = camera.yaw * 3.141592653589793 / 180;
		for (double side : {-24, -12, 0, 12, 24})
			for (double ahead : {-16, 0, 16})
			{
				auto at = *subject + Vec3<double>{side * std::sin(yaw) + ahead * std::cos(yaw),
				                                  ahead * std::sin(yaw) - side * std::cos(yaw), 6};
				// Of what this point lies in, only the vehicle's own place counts.
				int inside = -1;
				std::set<int> line;
				for (int i = 0; at.x >= 0 && at.y >= 0 && at.z >= 0 && at.x < 3200 && at.y < 3200 &&
				                at.z < 160;
				     i++, at += step)
				{
					const Vec3<int> p(at);
					const int cell = p.x / 32 + p.y / 32 * 100 + p.z / 16 * 10000;
					const int model = models[cell];
					if (inside < 0)
						inside = side || ahead ? model : 0;
					if (!model || model == inside || !input.layout[cell] ||
					    !input.tiles[input.layout[cell]]
					         .solid[p.x % 32 + p.y % 32 * 32 + p.z % 16 * 1024])
						continue;
					const auto known = blocks.try_emplace(model, i).first;
					known->second = std::min(known->second, double(i));
					line.insert(model);
				}
				row = std::max(row, line.size());
			}
		for (int cell : falling)
			blocks.erase(models[cell - 1]);
	}
	if (!subject && fades.empty())
		layout.clear();
	for (auto &slot : slots)
	{
		if (!slot.id)
			continue;
		const auto found = blocks.find(slot.id);
		if (found != blocks.end())
		{
			slot.clear = 0;
			slot.distance = found->second;
			slot.hidden = std::min(1.f, slot.hidden + dt / AWAY);
			blocks.erase(found);
			continue;
		}
		slot.clear += dt;
		if (!subject || slot.clear > WAIT)
			slot.hidden -= dt / BACK;
		if (slot.hidden <= 0)
		{
			slot = {};
			moved = true;
		}
	}
	for (const auto &[id, distance] : blocks)
		for (auto &slot : slots)
			if (!slot.id)
			{
				slot = {id, std::min(1.f, dt / AWAY), 0, distance};
				moved = true;
				break;
			}
	if (moved)
	{
		std::map<int, uint8_t> number;
		for (int i = 0; i < 255; i++)
			if (slots[i].id)
				number[slots[i].id] = i + 1;
		parts.assign(100000, 0);
		if (!number.empty())
			for (int i = 0; i < 100000; i++)
				if (const auto found = number.find(models[i]); found != number.end())
					parts[i] = found->second;
	}
	std::vector<const Model *> order;
	for (const auto &slot : slots)
		if (slot.id)
			order.push_back(&slot);
	std::sort(order.begin(), order.end(), [](const Model *a, const Model *b)
	          { return a->distance != b->distance ? a->distance < b->distance : a < b; });
	// Many layers in a row would hide the vehicle again, so draw each of them thinner.
	layers = glm::mix(layers, float(row), std::min(1.f, 10 * dt));
	const float least = std::min(LEAST, 1 - std::pow(1 - COVER, 1 / layers));
	fades.clear();
	for (const auto *slot : order)
		fades.push_back({int32_t(slot - slots) + 1,
		                 glm::mix(1.f, least, glm::smoothstep(0.f, 1.f, slot->hidden))});
}

bool CityFade::open(Vec3<int> part) const
{
	if (fades.empty() || part.x < 0 || part.y < 0 || part.z < 0 || part.x >= 100 || part.y >= 100 ||
	    part.z >= 10)
		return false;
	const int number = parts[part.x + part.y * 100 + part.z * 10000];
	return number && slots[number - 1].hidden > .5f;
}
} // namespace OpenApoc
