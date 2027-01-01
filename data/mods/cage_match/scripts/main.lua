-- Cage Match
--
-- Everywhere: J on an enemy next to you grabs them. Near an edge they go over it, else they hit
-- the floor. Tables and other light furniture break under a falling body.
-- In a base with captives: Alien Containment offers matches in a cage. No weapons. The winner gets
-- better, and a captive can fight again once it has recovered.

-- Change these to taste
local CHANCE = 60           -- percent to win a grapple against someone just as strong
local COST = 30             -- percent of the time units of a turn
local DAMAGE_PER_LEVEL = 18 -- for the one who falls. Whoever is underneath takes half.
local SLAM_DAMAGE = 6
local SLAM_STUN = 18
local KNOCKOUT = 25         -- stun beyond the victim's health after a throw
local TABLE = 50            -- features up to this constitution break under a falling body
local KICKOUT = 50          -- percent to survive the first slam that would end a cage match
local RECOVERY = 4          -- percent of its health that a captive gets back in an hour
local FIT = 50              -- percent of its health that a captive needs to fight
local CROWD = 12
local BEST = 100            -- training in the cage stops here

local CRASH = "DOODAD_29_EXPLODING_TERRAIN"

local LINES = {
	throw = {
		"OH NO! {a} throws {b} off the edge!",
		"GOOD GRIEF! {b} is going over the side!",
		"{a} has {b} up... DON'T DO IT! HE DID IT!",
	},
	table = {
		"THROUGH THE TABLE! {b} went right through it!",
		"The table is in PIECES! Somebody check on {b}!",
	},
	land = {
		"{b} fell {n} levels! Somebody stop this match!",
		"{n} LEVELS DOWN! {b} is broken in half!",
	},
	under = {
		"{b} landed right on top of {a}!",
	},
	slam = {
		"{a} plants {b} into the floor!",
		"What a slam! {a} drives {b} down!",
		"{b} bounces off the mat! {a} is not finished!",
	},
	miss = {
		"{b} slips out of the hold!",
		"{a} goes for the throw... and {b} blocks it!",
	},
	kickout = {
		"ONE! TWO! NO! {b} KICKS OUT!",
		"That had to be it... {b} IS STILL MOVING!",
	},
	bell = {
		"DING DING DING! {a} against {b}, and there is NO WAY OUT!",
	},
	climb = {
		"They are climbing the cage! This cannot end well!",
	},
	win = {
		"IT'S OVER! {a} WINS THE MATCH!",
		"RING THE BELL! {a} has done it!",
	},
}

local RING_NAMES = {
	"The Mauler", "Bonesaw", "Sledge", "The Widowmaker", "Acid Rain", "Big Ugly", "The Crusher",
	"Nightmare", "Two Ton", "The Specimen", "Havoc", "Cell Block", "The Abductor", "Meat Hook",
	"Dimension Gate", "Mister Probe",
}

-- [Commentary]

local names = {} -- ring names by unit, for this match

local function nameOf(unit)
	return names[unit.id] or unit.name
end

local function announce(kind, a, b, n)
	local lines = LINES[kind]
	local words = { a = a and nameOf(a), b = b and nameOf(b), n = n }
	local at = b or a
	local text = lines[game.random(1, #lines)]:gsub("{(%w)}", words)
	battle.say(text, at.x, at.y, at.z)
end

-- [Captives]
-- The game only counts captives. The mod remembers each one: name, health, when that was, results.

local function fighterKey(type, number)
	return "fighter " .. game.base() .. " " .. type .. " " .. number
end

local function loadFighter(key)
	local saved = game.load(key)
	if not saved then
		return {
			key = key, name = RING_NAMES[game.random(1, #RING_NAMES)], health = 100,
			hour = game.hours(), wins = 0, losses = 0, strength = 0,
		}
	end
	local name, health, hour, wins, losses, strength =
		saved:match("^(.-)|(%d+)|(%d+)|(%d+)|(%d+)|(%d+)$")
	-- The clock goes back to where it was after a battle
	local rested = math.max(0, game.hours() - math.tointeger(hour))
	return {
		key = key, name = name,
		health = math.min(100, math.tointeger(health) + rested * RECOVERY),
		hour = game.hours(), wins = math.tointeger(wins), losses = math.tointeger(losses),
		strength = math.tointeger(strength),
	}
end

local function saveFighter(f)
	game.save(f.key, table.concat({ f.name, f.health, f.hour, f.wins, f.losses, f.strength }, "|"))
end

local function captives()
	local all = {}
	for _, kind in ipairs(game.captives()) do
		if kind.throws and not kind.large then
			for number = 1, kind.count do
				local f = loadFighter(fighterKey(kind.type, number))
				saveFighter(f) -- keeps its ring name
				f.type, f.species = kind.type, kind.name
				all[#all + 1] = f
			end
		end
	end
	return all
end

-- [Setting up a match]

local function describe(f)
	local state = f.health < FIT and "recovering" or "ready"
	return ("%s, %s: %d%% %s, won %d, lost %d"):format(f.name, f.species, f.health, state, f.wins,
		f.losses)
end

local function pickCaptive(title, except, chosen)
	local choices = {}
	for _, f in ipairs(captives()) do
		if f.key ~= except then
			choices[#choices + 1] = { describe(f), function()
				if f.health < FIT then
					game.menu(f.name, "The doctors will not clear it to fight below " .. FIT
						.. "% health. Give it some hours.", { { "OK", function() end } })
				else
					chosen(f)
				end
			end }
		end
	end
	choices[#choices + 1] = { "Call it off", function() end }
	game.menu(title, "", choices)
end

local function soldierMatch()
	local choices = {}
	for _, s in ipairs(game.soldiers()) do
		if s.health * 100 >= s.max_health * FIT then
			choices[#choices + 1] = {
				("%s: strength %d, health %d/%d"):format(s.name, s.strength, s.health, s.max_health),
				function()
					pickCaptive("Against", nil, function(f)
						game.save("match", "soldier")
						game.save("away", f.key)
						game.stage({ map = "BATTLEMAP_CAGE", soldiers = { s.id }, enemies = { f.type },
							spectators = CROWD })
					end)
				end,
			}
		end
	end
	choices[#choices + 1] = { "Call it off", function() end }
	game.menu("Who steps into the cage?", "No weapons, no armor. Wounds are real.", choices)
end

local function alienMatch()
	pickCaptive("In this corner", nil, function(home)
		pickCaptive(home.name .. " against", home.key, function(away)
			game.save("match", "aliens")
			game.save("home", home.key)
			game.save("away", away.key)
			game.stage({ map = "BATTLEMAP_CAGE", allies = { home.type }, enemies = { away.type },
				spectators = CROWD })
		end)
	end)
end

game.on("containment", function()
	local all = captives()
	if #all == 0 then
		return false
	end
	local choices = {
		{ "Manage the captives" }, -- what the button always did
		{ "Cage match: agent against alien", soldierMatch },
	}
	if #all > 1 then
		choices[#choices + 1] = { "Cage match: alien against alien", alienMatch }
	end
	game.menu("Alien Containment", "", choices)
	return true
end)

-- [Grappling]

-- 50 to 150 percent
local function vary(amount)
	return math.max(1, amount * game.random(50, 150) // 100)
end

-- Nobody dies in the cage
local function hurt(victim, damage, attacker)
	if game.load("match") then
		damage = math.min(damage, victim.health - 1)
	end
	if damage > 0 and not victim.dead then
		victim:damage(damage, attacker)
	end
end

-- The eight directions in a circle
local AROUND = { { 0, -1 }, { 1, -1 }, { 1, 0 }, { 1, 1 }, { 0, 1 }, { -1, 1 }, { -1, 0 }, { -1, -1 } }

-- The way over the edge behind or beside the victim, if there is one
local function edge(attacker, victim)
	local dx = math.floor(victim.x) - math.floor(attacker.x)
	local dy = math.floor(victim.y) - math.floor(attacker.y)
	local ahead
	for i, way in ipairs(AROUND) do
		if way[1] == dx and way[2] == dy then
			ahead = i
		end
	end
	for _, turn in ipairs({ 0, 1, 7, 2, 6 }) do
		local way = AROUND[(ahead - 1 + turn) % 8 + 1]
		local levels = victim:drop(way[1], way[2])
		if levels and levels > 0.9 then
			return way
		end
	end
end

local function canGrab(attacker, victim)
	return victim.conscious and not attacker.large and not victim.large
		and attacker:hostile(victim) and attacker:reaches(victim)
end

game.on("key", function(key, unit, x, y, z)
	if key ~= "J" or not unit or not unit.conscious then
		return false
	end
	local victim = battle.unit_at(x, y, z)
	if not victim or not canGrab(unit, victim) then
		return false -- an ordinary jump
	end
	unit:act("grapple", victim)
	return true
end)

local kickedOut = {}

local function slam(attacker, victim)
	local stun = vary(SLAM_STUN)
	local left = victim.health - victim.stunned
	announce("slam", attacker, victim)
	if game.load("match") and stun >= left and not kickedOut[victim.id] then
		kickedOut[victim.id] = true
		if game.random(1, 100) <= KICKOUT then
			announce("kickout", attacker, victim)
			stun = left - 1
		end
	end
	if stun > 0 then
		victim:stun(stun, attacker)
	end
	-- Lost health brings the knockout nearer, so a wrestler who kicked out is spared it
	if victim.health - victim.stunned > SLAM_DAMAGE * 2 then
		hurt(victim, vary(SLAM_DAMAGE), attacker)
	end
end

game.on("grapple", function(attacker, victim)
	if not canGrab(attacker, victim) or not attacker:spend(COST) then
		return
	end
	local chance = math.max(5, math.min(95, CHANCE + attacker.strength - victim.strength))
	if game.random(1, 100) > chance then
		announce("miss", attacker, victim)
		return
	end
	local way = edge(attacker, victim)
	if not way then
		slam(attacker, victim)
		return
	end
	announce("throw", attacker, victim)
	victim:stun(victim.health + KNOCKOUT, attacker)
	if victim:fling(way[1], way[2]) then
		-- Saved, so that the landing still counts if the player saves in mid-air
		game.save("thrown " .. victim.id, attacker.id)
		battle.watch(victim)
	end
end)

game.on("land", function(victim, levels)
	local thrower = game.load("thrown " .. victim.id)
	if not thrower then
		return
	end
	game.save("thrown " .. victim.id, nil)
	local attacker = battle.unit(thrower)
	local x, y, z = victim.x, victim.y, victim.z
	local under = battle.unit_at(x, y, z)
	battle.effect(CRASH, x, y, z)
	local damage = vary(math.max(1, levels) * DAMAGE_PER_LEVEL)
	if battle.smash(x, y, z, TABLE) > 0 then
		announce("table", attacker, victim)
	else
		announce("land", attacker, victim, math.max(1, levels))
	end
	if under and under ~= victim then
		announce("under", under, victim)
		hurt(under, math.max(1, damage // 2), attacker)
	end
	hurt(victim, damage, attacker)
end)

-- [The match]

local RING = { 10, 10, 0 }
-- On the roof of the cage, above the announcers
local LEDGE = { home = { 12, 9, 2 }, away = { 13, 9, 2 } }

local clock = 0
local climbAt

-- The two wrestlers, and everyone who came to watch
local function corners()
	local home, away
	local crowd = {}
	for _, unit in ipairs(battle.units()) do
		if unit.player then
			home = unit
		elseif unit.owner == "ORG_ALIEN" then
			away = unit
		else
			crowd[#crowd + 1] = unit
		end
	end
	return home, away, crowd
end

-- The captives behind the wrestlers. A soldier has none.
local function records()
	local home = game.load("home")
	return home and loadFighter(home), loadFighter(game.load("away"))
end

local function introduce()
	local home, away = corners()
	local homeRecord, awayRecord = records()
	names = { [away.id] = awayRecord.name }
	if homeRecord then
		names[home.id] = homeRecord.name
	end
end

game.on("battle_start", function(staged)
	clock, climbAt, names, kickedOut = 0, nil, {}, {}
	if not staged or not game.load("match") then
		game.save("match", nil)
		return
	end
	local home, away, crowd = corners()
	local homeRecord, awayRecord = records()
	local function prepare(unit, record)
		unit:control()
		unit:set("strength", unit.strength + record.strength)
		unit:set("health", math.max(1, unit.max_health * record.health // 100))
	end
	prepare(away, awayRecord)
	if homeRecord then
		prepare(home, homeRecord)
	end
	for _, fan in ipairs(crowd) do
		fan:control()
	end
end)

local function at(unit, spot)
	return math.floor(unit.x) == spot[1] and math.floor(unit.y) == spot[2]
		and math.floor(unit.z + 0.5) == spot[3]
end

local function think(unit, foe, spot)
	if not unit.conscious or unit.falling or unit.moving or not foe.conscious then
		return
	end
	if unit:reaches(foe) then
		-- On the roof, the one at the edge waits for the other
		if game.random(1, 100) <= 60 then
			unit:act("grapple", foe)
		end
	elseif spot then
		if not at(unit, spot) then
			unit:move(spot[1], spot[2], spot[3])
		end
	else
		-- To the near side of the opponent
		local function step(from, to)
			return from < to and -1 or from > to and 1 or 0
		end
		local fx, fy, fz = math.floor(foe.x), math.floor(foe.y), math.floor(foe.z + 0.3)
		unit:move(fx + step(math.floor(foe.x), math.floor(unit.x)) * -1,
			fy + step(math.floor(foe.y), math.floor(unit.y)) * -1, fz)
	end
end

game.on("second", function()
	local match = game.load("match")
	if not match then
		return
	end
	local home, away, crowd = corners()
	if not home or not away then
		return
	end
	if not next(names) then
		introduce() -- also after loading a save
	end
	clock = clock + 1
	if clock == 1 then
		announce("bell", home, away)
	end
	if battle.over() then
		if kickedOut.over == nil then
			kickedOut.over = true
			announce("win", home.conscious and home or away)
		end
		return
	end
	if match == "aliens" then
		climbAt = climbAt or game.random(10, 20)
		if clock == climbAt then
			announce("climb", home, away)
		end
		local climb = clock >= climbAt
		think(home, away, climb and LEDGE.home)
		think(away, home, climb and LEDGE.away)
	else
		think(away, home)
	end
	if clock % 3 == 0 and #crowd > 0 then
		local fan = crowd[game.random(1, #crowd)]
		if fan.conscious and not fan.moving then
			fan:face(RING[1], RING[2], RING[3])
		end
	end
end)

-- What a winning soldier gets better at, for good
local function train(unit)
	local gains = {}
	local stats = { "strength", "max_health", "reactions", "bravery" }
	for _ = 1, 2 do
		local stat = table.remove(stats, game.random(1, #stats))
		-- Bravery comes in tens
		local gain = stat == "bravery" and 10 or game.random(1, 3)
		local new = math.min(BEST, unit[stat] + gain)
		if new > unit[stat] then
			gains[#gains + 1] = ("%s +%d"):format(stat:gsub("max_", ""), new - unit[stat])
			unit:set(stat, new)
		end
	end
	return #gains > 0 and table.concat(gains, ", ") or "nothing left to learn"
end

game.on("battle_end", function(staged, won)
	local match = game.load("match")
	if not staged or not match then
		return
	end
	local home, away = corners()
	local homeRecord, awayRecord = records()
	local function result(unit, record, winner)
		record.health = math.max(1, unit.health * 100 // unit.max_health)
		if winner then
			record.wins = record.wins + 1
			record.strength = math.min(30, record.strength + 1)
		else
			record.losses = record.losses + 1
			record.health = math.min(record.health, 30)
		end
		saveFighter(record)
	end
	result(away, awayRecord, not won)
	local text
	if homeRecord then
		result(home, homeRecord, won)
		local winner, loser = homeRecord, awayRecord
		if not won then
			winner, loser = awayRecord, homeRecord
		end
		text = ("%s beats %s and grows stronger.\nIt has won %d and lost %d."):format(winner.name,
			loser.name, winner.wins, winner.losses)
	elseif won then
		text = ("%s beats %s!\n%s"):format(home.name, awayRecord.name, train(home))
	else
		text = ("%s beats %s and grows stronger."):format(awayRecord.name, home.name)
	end
	for _, key in ipairs({ "match", "home", "away" }) do
		game.save(key, nil)
	end
	game.menu("The winner", text, { { "OK", function() end } })
end)
