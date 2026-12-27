"""Real-time battles fought the way a careful player fights them: pause, look, order, run on.

The older loop in oa_play._fight_battle lets the battle run at full speed between clicks, so at the
automation's simulation rate a squad fought for ten or twenty seconds on one order. Here the
battle is held (the harness "fence", which stops the clock exactly as the pause button does) while
the squad is observed and ordered, then runs for a short slice.

Decisions use gs battle_squad, battle_objectives and battle_exits, which report only what the
player's side has seen. Orders are the ordinary selection, move, fire and throw clicks. Whole-squad
moves use squad_to, the same order as selecting everyone and clicking the tile.
"""
from __future__ import annotations

import re
import time
from collections import Counter

TICKS_PER_SECOND = 144
SLICE = TICKS_PER_SECOND // 2
CONTACT_HOLD_S = 4        # keep the firing line this long after the last hostile was in sight
PRESS_S = 6               # a standoff this long is broken by closing in
SPLIT_S = 25              # with nobody in sight this long, the squads search apart
LEG_S = 25                # a search leg that has not arrived by now is replaced
SUPPORT_RANGE = 18        # soldiers further than this from a contact close up instead of waiting
FUSE_S = 6
SOFT_TILE = 30            # an objective no tougher than this breaks under ordinary gunfire
EGG = "AGENTTYPE_MULTIWORM_EGG"
# Guns whose hit breaks a hard objective tile, so it can be done from outside the blast.
LAUNCHERS = ("AEQUIPMENTTYPE_MARSEC_HEAVY_LAUNCHER", "AEQUIPMENTTYPE_DEVASTATOR_CANNON")
SHOT_S = 3                # one aimed shot at an objective and its flight
SHOTS_PER_STAND = 2       # a tile that survives this many shots is hidden from where he stands
SHOOTERS_PER_TILE = 2     # the other launchers save their few missiles for the next tile
MISSILES_PER_TILE = 6     # a tile that survives this many is left to the charges
BREAKERS = ("AEQUIPMENTTYPE_VORTEX_MINE", "AEQUIPMENTTYPE_MARSEC_HIGH_EXPLOSIVE")


def parse_units(raw: str | None) -> list[dict]:
    """The mine= or foes= field of gs battle_squad."""
    units = []
    for entry in (raw or "-").split(";"):
        bits = entry.split(":")
        if len(bits) < 3:
            continue
        unit = {"id": bits[0], "at": tuple(int(v) for v in bits[1].split(","))}
        for field in bits[2:]:
            key, _, value = field.partition("=")
            unit[key] = int(value) if re.fullmatch(r"-?\d+", value) else value
        units.append(unit)
    return units


def parse_tiles(raw: str | None) -> list[tuple[int, int, int, int]]:
    return [tuple(int(v) for v in t.split(",")) for t in (raw or "-").split(";") if "," in t]


def distance(a, b) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (3 * (a[2] - b[2])) ** 2) ** 0.5


def centroid(units: list[dict]) -> tuple[float, float, float]:
    n = max(1, len(units))
    return tuple(sum(u["at"][i] for u in units) / n for i in range(3))


def grenades(unit: dict) -> dict[str, int]:
    return {k: int(v) for part in str(unit.get("nades", "-")).split("+") if "~" in part
            for k, v in [part.split("~", 1)]}


def losing(started: int, squad: list[dict], foes: list[dict]) -> bool:
    """Leave before the squad is spent: soldiers are worth more than any building sweep."""
    fit = [u for u in squad if u["hp"] * 2 > u["max"]]
    foes = [f for f in foes if f.get("kind") != EGG]      # eggs cannot chase anyone
    if not squad:
        return False
    return (len(fit) * 2 < started and len(foes) >= len(fit)) or len(foes) > 3 * len(squad)


def hurt(started: int, squad: list[dict]) -> bool:
    """Somebody is down or badly wounded. A building is cleared even by a squad that leaves, so
    past this point the fight there costs more than it earns."""
    return len(squad) < started or any(u["hp"] * 2 < u["max"] for u in squad)


def can_fight(unit: dict) -> bool:
    return unit.get("gun", "-") != "-" and (unit.get("rounds", 0) > 0 or unit.get("clips", 0) > 0) \
        and unit.get("control", 1) == 1


def spent(started: int, squad: list[dict], tiles: list[tuple]) -> bool:
    """Half the raid is gone and nobody left can break an objective tile that has been seen."""
    fit = [u for u in squad if u["hp"] * 2 > u["max"]]
    return bool(tiles) and len(fit) * 2 < started and all(t[3] > SOFT_TILE for t in tiles) \
        and not any(set(grenades(u)) & set(BREAKERS) or (u.get("gun") in LAUNCHERS and can_fight(u))
                    for u in squad)


class Commander:
    """One battle. step() returns None while it goes on, or the reason control should return."""

    def __init__(self, d, mission: str, started: int, leave_at_once: bool = False):
        self.d, self.h = d, d.h
        self.mission, self.started = mission, started
        self.leave_at_once = leave_at_once
        self.may_leave = mission != "base_defense"
        self.last_contact = -10 ** 9
        self.now = 0
        self.t0 = None
        self.manned: dict[int, int] = {}      # squad -> soldiers still up in it
        self.legs: dict[int, tuple] = {}      # group -> (tile, ordered at)
        self.visited: dict[tuple, int] = {}   # ground cell -> when a soldier was last near it
        self.barred: dict[tuple, int] = {}    # ground cell -> not worth another try before this
        self.halted_since = None
        self.want_out = False
        self.lost_reported = 0
        self.last_state = ""
        self.charge: dict | None = None       # the demolition under way
        self.no_throw: set[tuple] = set()     # (column, tile) a throw did not work from
        self.unable: set[str] = set()         # soldiers whose last charge stayed in the hand
        self.gunners: dict[str, dict] = {}    # soldier -> the objective he is shooting at
        self.no_shot: set[tuple] = set()      # (tile, ground cell) that did not work
        self.missiles = Counter()             # tile -> missiles spent on it

    # -- plumbing ------------------------------------------------------------------------------
    def gs(self, query: str) -> dict:
        from oa_play import battle_gs
        return battle_gs(self.d, query)

    def run_for(self, ticks: int) -> bool:
        """Let the battle run `ticks`, then hold it. False when the battle is no longer there."""
        reply = self.gs(f"fence {self.now + ticks}")
        if "ticks" not in reply:
            return False
        target = self.now + ticks
        deadline = time.time() + 20
        while time.time() < deadline:
            reply = self.gs(f"fence {target}")
            if "ticks" not in reply:
                return False
            self.now = int(reply["ticks"])
            if self.now >= target:
                return True
            if self.d.status().stage != "BattleView":
                return False
            time.sleep(0.005)
        return False

    def centre(self, tile) -> tuple[int, int]:
        """Bring a tile to the middle of the screen and return the point that clicks it."""
        self.gs("centre {} {} {}".format(*tile[:3]))
        st = self.d.status()
        x, y = st.w // 2, st.h // 2
        for dx, dy in ((0, 0), (0, 8), (0, -8), (0, 16), (12, 0), (-12, 0), (0, -16)):
            if self.gs(f"pick {x + dx} {y + dy}").get("tile") == "{},{},{}".format(*tile[:3]):
                return x + dx, y + dy
        return x, y

    def press(self, control: str) -> bool:
        return self.h.send(f"control {control}").startswith("OK")

    def select(self, unit: dict) -> None:
        """Select exactly this soldier: pick his squad, then click him.

        Clicking the only soldier selected clears the selection, so the last one left in a squad
        is taken out of it first.
        """
        squad = int(unit.get("squad", 0))
        self.press(f"SQUAD_{squad + 1}_OVERLAY")
        x, y = self.centre(unit["at"])
        if self.manned.get(squad, 0) < 2:
            self.with_keys(["Left Ctrl"], lambda: self.h.click_xy(x, y, button="right"))
        self.h.click_xy(x, y)

    def with_keys(self, keys, action) -> None:
        for k in keys:
            self.h.send(f"keydown {k}")
        self.h.send("status")
        time.sleep(0.03)
        try:
            action()
        finally:
            for k in keys:
                self.h.send(f"keyup {k}")

    def squads(self, squad: list[dict]) -> list[int]:
        return sorted({int(u.get("squad", 0)) for u in squad if int(u.get("squad", 0)) >= 0})

    def each_squad(self, squad: list[dict], *controls: str) -> None:
        for s in self.squads(squad):
            self.press(f"SQUAD_{s + 1}_OVERLAY")
            for c in controls:
                self.press(c)

    # -- orders --------------------------------------------------------------------------------
    def opening(self, squad: list[dict]) -> None:
        self.each_squad(squad, "BUTTON_AIMED", "BUTTON_AGGRESSIVE", "BUTTON_WALK",
                        "BUTTON_MOVE_INDIVIDUALLY")
        # A missile fired at will at a nearby alien hurts the squad more than the alien.
        for unit in squad:
            if self.mission == "raid_aliens" and unit.get("gun") in LAUNCHERS:
                self.select(unit)
                self.press("BUTTON_CEASE_FIRE")

    def contact(self, squad: list[dict], foes: list[dict]) -> None:
        """Soldiers near a hostile stop and face it, and at-will fire does the rest; the others
        close up. A turn order replaces the walk. A standoff ends with the nearest pressing in."""
        near_foe = {u["id"]: min(foes, key=lambda f: distance(f["at"], u["at"])) for u in squad}
        near = [u for u in squad
                if distance(near_foe[u["id"]]["at"], u["at"]) <= SUPPORT_RANGE]
        if self.halted_since is None:
            self.halted_since = self.now
            self.legs.clear()
            far = [u for u in squad if u not in near]
            if far:
                self.move(near_foe[far[0]["id"]]["at"], far)
            for unit in near:
                self.move(unit["at"], [unit])
            if near:
                self.face(near, near_foe[near[0]["id"]]["at"])
        elif self.now - self.halted_since > PRESS_S * TICKS_PER_SECOND:
            self.halted_since = self.now - (PRESS_S - 3) * TICKS_PER_SECOND
            lead = sorted(squad, key=lambda u: distance(near_foe[u["id"]]["at"], u["at"]))[:4]
            for unit in lead:
                self.move(near_foe[unit["id"]]["at"], [unit])

    def face(self, squad: list[dict], tile) -> None:
        x, y = self.centre(tile)
        for s in self.squads(squad):
            self.press(f"SQUAD_{s + 1}_OVERLAY")
            self.with_keys(["Left Alt"], lambda: self.h.click_xy(x, y, button="right"))

    def move(self, tile, squad: list[dict]) -> bool:
        reply = self.gs("squad_to {} {} {} ".format(*tile[:3]) + " ".join(u["id"] for u in squad))
        return int(reply.get("ordered", "0") or 0) > 0

    def ready(self, unit: dict, item: str) -> dict | None:
        """Select him with the charge in his left hand; returns that hand's icon."""
        self.select(unit)
        if unit.get("left") != item:
            self.press("BUTTON_INVENTORY")
            if not self.until("AEquipScreen"):
                self.d.say(f"  [command] {unit['id']} could not open his inventory")
                return None
            reply = self.h.send(f"action aequip_hand {item}")
            self.press("BUTTON_OK")
            if not self.until("BattleView") or not reply.startswith("OK"):
                self.d.say(f"  [command] {unit['id']} could not ready {item}: {reply}")
                return None
        return self.h.ui("CLICKY_LEFT_HAND").get("CLICKY_LEFT_HAND")

    def throw(self, unit: dict, item: str, tile) -> None:
        """Right-click the hand, which primes the charge to go off on impact, and click the tile."""
        icon = self.ready(unit, item)
        if icon:
            self.h.click_xy(icon["x"] + icon["w"] // 2, icon["y"] + icon["h"] // 2, button="right")
            self.h.send("status")
            self.h.click_xy(*self.centre(tile))

    def plant(self, unit: dict, item: str) -> None:
        """Left-click the hand, set the fuse, and drop the charge where he stands."""
        icon = self.ready(unit, item)
        if icon:
            self.h.click_xy(icon["x"] + icon["w"] // 2, icon["y"] + icon["h"] // 2)
            self.h.send("status")
            self.h.send(f"control DELAY_SLIDER set {FUSE_S * 4}")
            self.press("BUTTON_OK")
            self.press("BUTTON_RUN")
            self.press("BUTTON_LEFT_HAND_DROP")

    def until(self, stage: str, seconds: float = 5.0) -> bool:
        deadline = time.time() + seconds
        while time.time() < deadline:
            if self.d.status().stage == stage:
                return True
            time.sleep(0.02)
        return False

    def fire_tile(self, unit: dict, tile) -> None:
        self.select(unit)
        x, y = self.centre(tile)
        self.with_keys(["Left Shift", "Left Alt"], lambda: self.h.click_xy(x, y))

    # -- leaving -------------------------------------------------------------------------------
    def leave(self) -> int:
        """Abort only when the box would say nobody is lost. Returns how many would be."""
        lost = int(self.gs("battle_abort").get("lost", "99"))
        if lost:
            return lost
        for _ in range(12):
            stage = self.d.status().stage
            if stage == "BattleView":
                self.h.key("Escape")
            elif stage == "InGameOptions":
                self.press("BUTTON_EXIT_BATTLE")
            elif stage == "MessageBox":
                self.press("BUTTON_YES")
            else:
                self.d.say("  [command] left the battle with no units lost")
                break
            time.sleep(0.25)
        return 0

    # -- the decision --------------------------------------------------------------------------
    def step(self) -> str | None:
        view = self.gs("battle_squad")
        if "mine" not in view:
            return "no-battle"
        squad, foes = parse_units(view["mine"]), parse_units(view["foes"])
        self.manned = Counter(int(u.get("squad", 0)) for u in squad)
        if self.t0 is None:
            reply = self.gs("fence 1")
            self.now = int(reply.get("ticks", 0))
            self.t0 = self.now
            self.press("BUTTON_SPEED3")
            self.opening(squad)
        if not squad:
            return None if self.run_for(SLICE) else "ended"

        summary = f"{len(squad)} up, {len(foes)} hostile(s) in sight"
        if summary != self.last_state:
            self.d.say(f"  [command] {(self.now - self.t0) // TICKS_PER_SECOND}s: {summary}")
            self.last_state = summary
        self.d.last_battle["survivors"] = len(squad)

        if foes:
            self.last_contact = self.now
        if self.may_leave and (self.leave_at_once or self.want_out or
                               losing(self.started, squad, foes) or
                               (self.mission == "extermination" and foes
                                and hurt(self.started, squad))):
            lost = self.leave()
            if lost == 0:
                self.d.last_battle.update(withdrew=True)
                return "left"
            if not self.want_out:
                self.d.say(f"  [command] leaving now would lose {lost}; falling back first")
            self.want_out = True
            self.leave_at_once = False
            self.fall_back(squad, foes)
            return None if self.run_for(SLICE) else "ended"

        busy = set()
        if self.mission == "raid_aliens":
            if self.gs("battle").get("building_disabled") == "1":
                self.d.say("  [command] building disabled; leaving")
                self.want_out = True
                return None
            tiles = parse_tiles(self.gs("battle_objectives").get("at"))
            if spent(self.started, squad, tiles):
                self.d.say(f"  [command] {len(squad)} left and nothing to break the rest with")
                self.want_out = True
                return None
            busy = self.shoot_objectives(squad, foes, tiles)
            sapper = self.break_objectives([u for u in squad if u["id"] not in busy], foes,
                                           [t for t in tiles if t[3] > SOFT_TILE])
            busy.add(sapper)
        fighters = [u for u in squad if can_fight(u) and u["id"] not in busy]
        if foes and fighters:
            self.contact(fighters, foes)
        elif fighters and not self.charge and self.now - self.last_contact > CONTACT_HOLD_S * TICKS_PER_SECOND:
            self.search(fighters)
        return None if self.run_for(SLICE) else "ended"

    def fall_back(self, squad: list[dict], foes: list[dict]) -> None:
        exits = parse_tiles(self.gs("battle_exits").get("at"))
        if not exits:
            return
        here = centroid(squad)
        self.each_squad(squad, "BUTTON_RUN")
        self.move(min(exits, key=lambda e: distance(e, here)), squad)

    def search(self, squad: list[dict]) -> None:
        """Walk to the edge of the explored map, then back over the ground seen longest ago."""
        self.halted_since = None
        apart = self.mission != "raid_aliens" and self.now - max(self.last_contact, self.t0) > SPLIT_S * TICKS_PER_SECOND
        groups = {}
        for unit in squad:
            groups.setdefault(int(unit.get("squad", 0)) if apart else -1, []).append(unit)
        ground = None
        cell = lambda t: (t[0] // 8, t[1] // 8, t[2])
        for unit in squad:
            self.visited[cell(unit["at"])] = self.now
        for g in [g for g in self.legs if g not in groups]:
            del self.legs[g]
        for g, units in groups.items():
            leg = self.legs.get(g)
            if leg:
                tile, since = leg
                if any(distance(u["at"], tile) < 3 for u in units):
                    self.visited[cell(tile)] = self.now
                    # An edge still there after a visit is a wall, not a way on.
                    self.barred[cell(tile)] = self.now + (300 if tile[3] else 20) * TICKS_PER_SECOND
                elif self.now - since > LEG_S * TICKS_PER_SECOND or \
                        (self.now - since > 3 * TICKS_PER_SECOND
                         and not any(u.get("moving") for u in units)):
                    self.barred[cell(tile)] = self.now + 120 * TICKS_PER_SECOND
                else:
                    continue
                del self.legs[g]
            if ground is None:
                ground = [t for t in parse_tiles(self.gs("battle_ground").get("at"))
                          if self.barred.get(cell(t), 0) <= self.now]
            taken = [t for t, _ in self.legs.values()]
            here = centroid(units)
            free = [t for t in ground if all(distance(t, o) > 12 for o in taken)] or ground
            edge = [t for t in free if t[3] > 0]
            order = sorted(edge, key=lambda t: distance(t, here) - t[3]) or \
                sorted(free, key=lambda t: (self.visited.get(cell(t), 0) // (10 * TICKS_PER_SECOND),
                                            distance(t, here)))
            for tile in order[:6]:
                if self.move(tile, units):
                    self.legs[g] = (tile, self.now)
                    break
                self.barred[cell(tile)] = self.now + 120 * TICKS_PER_SECOND

    def shoot_objectives(self, squad: list[dict], foes: list[dict], tiles: list[tuple]) -> set:
        """Shoot at the objectives each gun can break. Returns the soldiers doing it.

        Everyone can break a soft tile, but half the squad keeps fighting while hostiles are in
        sight. Hard tiles are left to the launchers, which fire from outside the blast.
        """
        soft = [t for t in tiles if t[3] <= SOFT_TILE]
        armed = [u for u in squad if can_fight(u)]
        within_reach = [t for t in tiles if self.missiles[t] < MISSILES_PER_TILE]
        plans = [(u, within_reach) for u in armed if u["gun"] in LAUNCHERS]
        if soft:
            rifles = sorted((u for u in armed if u["gun"] not in LAUNCHERS),
                            key=lambda u: min(distance(u["at"], t) for t in soft))
            plans += [(u, soft) for u in (rifles[:len(squad) // 2] if foes else rifles)]
        cell = lambda t: (t[0] // 3, t[1] // 3, t[2])
        for uid in set(self.gunners) - {u["id"] for u, wanted in plans if wanted}:
            del self.gunners[uid]
        for unit, wanted in plans:
            if not wanted:
                continue
            job = self.gunners.setdefault(unit["id"], {"tile": None, "until": 0, "shots": 0})
            if self.now < job["until"]:
                continue
            if job["tile"] not in wanted:
                taken = Counter(j["tile"] for u, j in self.gunners.items() if u != unit["id"])
                if unit["gun"] in LAUNCHERS:
                    wanted = [t for t in wanted if taken[t] < SHOOTERS_PER_TILE]
                    if not wanted:
                        del self.gunners[unit["id"]]
                        continue
                job.update(shots=0, tile=min(
                    wanted, key=lambda t: (taken[t] > 0, distance(unit["at"], t))))
                self.d.say(f"  [command] {unit['id']} takes the objective at {job['tile'][:3]}; "
                           f"{len(tiles)} seen")
            tile, near = job["tile"], 8 if unit["gun"] in LAUNCHERS else 3
            here = (tile, cell(unit["at"]))
            if job["shots"] >= SHOTS_PER_STAND:
                self.no_shot.add(here)
            if near <= distance(unit["at"], tile) <= near + 6 and here not in self.no_shot:
                self.fire_tile(unit, tile)
                self.missiles[tile] += unit["gun"] in LAUNCHERS
                job.update(shots=job["shots"] + 1, until=self.now + SHOT_S * TICKS_PER_SECOND)
                continue
            stands = [t for t in parse_tiles(
                self.gs("battle_ground {} {} {}".format(*tile[:3])).get("at"))
                if near <= distance(t, tile) <= near + 6 and (tile, cell(t)) not in self.no_shot]
            if stands:
                self.move(min(stands, key=lambda t: distance(t, unit["at"])), [unit])
            else:
                self.no_shot = {n for n in self.no_shot if n[0] != tile}
            job.update(shots=0, until=self.now + 4 * TICKS_PER_SECOND)
        return set(self.gunners)

    def break_objectives(self, squad: list[dict], foes: list[dict],
                         tiles: list[tuple]) -> str | None:
        """Blow up one column of objective tiles at a time. Returns the soldier doing it.

        A charge breaks an objective within two tiles of where it lands and still hurts at
        seven, so the thrower stands off and everyone else clears out first.
        """
        # The left hand must hold a charge or be free to take one.
        carried = lambda u: next((n for n in BREAKERS if grenades(u).get(n)
                                  and u.get("left", "-") in ("-", n)), None)
        columns: dict[tuple, list] = {}
        for t in tiles:
            key = next((k for k in columns if abs(k[0] - t[0]) + abs(k[1] - t[1]) <= 2), t[:2])
            columns.setdefault(key, []).append(t[:3])
        by_id = {u["id"]: u for u in squad}
        c = self.charge
        if c and (c["unit"] not in by_id or c["column"] not in columns or
                  not carried(by_id[c["unit"]])):
            if c["column"] not in columns:
                self.d.say(f"  [command] objective at {c['column']} destroyed; "
                           f"{len(columns)} more seen")
            c = self.charge = None
        if not c:
            plans = [(distance(u["at"], ts[len(ts) // 2]), u["id"], key)
                     for key, ts in columns.items() for u in squad
                     if carried(u) and u.get("control", 1) == 1]
            if not plans:
                return None
            # Someone else tries first; once everybody has failed, all may try again.
            plans = [p for p in plans if p[1] not in self.unable] or plans
            _, uid, key = min(plans)
            c = self.charge = {"unit": uid, "column": key, "stage": "pick"}
        unit = by_id[c["unit"]]
        target = columns[c["column"]][len(columns[c["column"]]) // 2]
        item = carried(unit)
        # A Marsec charge is far too heavy to throw: it is set down beside the target on a fuse.
        thrown = item == "AEQUIPMENTTYPE_VORTEX_MINE"
        ground = parse_tiles(self.gs("battle_ground {} {} {}".format(*target)).get("at"))
        away = [t for t in ground if distance(t, target) >= 9]
        if c["stage"] == "set":
            if sum(grenades(unit).values()) < c["held"]:
                if not c.get("ran"):
                    c["ran"] = True
                    if away:
                        self.move(min(away, key=lambda t: distance(t, unit["at"])), [unit])
                if self.now - c["since"] > (FUSE_S + 2) * TICKS_PER_SECOND:
                    c["stage"] = "pick"
                return c["unit"]
            if self.now - c["since"] > 3 * TICKS_PER_SECOND:
                self.d.say(f"  [command] {c['unit']} could not use it at {c['stand'][:3]}")
                self.no_throw.add((c["column"], c["stand"]))
                self.unable.add(c["unit"])
                self.charge = None
                return None
        if c["stage"] == "pick":
            reach = (4, 8) if thrown else (0, 2.3)
            stands = [t for t in ground
                      if reach[0] <= min(distance(t, o) for o in columns[c["column"]]) <= reach[1]
                      and not any(k == c["column"] and distance(s, t) < (2 if thrown else 1)
                                  for k, s in self.no_throw)]
            if not stands:
                self.d.say(f"  [command] no place left to blow up {c['column']} from")
                self.no_throw = {n for n in self.no_throw if n[0] != c["column"]}
                self.charge = None
                return None
            c["stand"] = min(stands, key=lambda t: distance(t, unit["at"]))
            c.update(stage="walk", since=self.now, ran=False)
            self.d.say(f"  [command] {c['unit']} to {c['stand'][:3]} to blow up {target}")
            self.move(c["stand"], [unit])
            if not foes:
                self.move(c["stand"], [u for u in squad if u is not unit])
        if c["stage"] == "walk":
            if distance(unit["at"], c["stand"]) < 1.5:
                c.update(stage="clear", since=self.now)
                for u in squad:
                    if u is not unit and away and distance(u["at"], target) < 8:
                        self.move(min(away, key=lambda t: distance(t, u["at"])), [u])
            elif self.now - c["since"] > LEG_S * TICKS_PER_SECOND:
                self.no_throw.add((c["column"], c["stand"]))
                c["stage"] = "pick"
        if c["stage"] == "clear" and (
                all(u is unit or distance(u["at"], target) >= 7 for u in squad)
                or (self.now - c["since"] > 4 * TICKS_PER_SECOND and
                    (not thrown or all(u is unit or distance(u["at"], target) >= 5
                                       for u in squad)))):
            c.update(stage="set", since=self.now, held=sum(grenades(unit).values()))
            if thrown:
                self.throw(unit, item, target)
            else:
                self.plant(unit, item)
        return c["unit"]


def command_battle(d, mission: str, started: int, deadline: float,
                   leave_at_once: bool = False) -> str:
    """Fight from the first BattleView frame until the stage changes; returns why it stopped."""
    commander = Commander(d, mission, started, leave_at_once)
    try:
        while time.time() < deadline:
            stage = d.status().stage
            if stage != "BattleView":
                if stage == "NotificationScreen" and d.dismiss_modal(d.status()):
                    continue
                return stage
            reason = commander.step()
            if reason:
                return reason
        return "timeout"
    finally:
        commander.gs("fence 0")
