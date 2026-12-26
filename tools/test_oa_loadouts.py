#!/usr/bin/env python3
"""Role policy, market budget and observed slot verification; no game launch."""
from collections import Counter
from copy import deepcopy
from unittest.mock import patch

import oa_loadouts as policy
import oa_play


def item(ident, kind, **attrs):
    return dict(id=ident, name=ident, kind=kind, slot="Body", armor=0, weight=1, flight=0,
                damage=0, range=0, accuracy=0, fire_ticks=1, capacity=1, recharge=0,
                burst=1, explosive=0, damage_type="-", ammo=[], research=1, usable=1,
                price=100, market=100, store_space=1, stores={"B": 1000}, incoming={},
                modifiers={}, **{}) | attrs


def catalog():
    items = [item("RIFLE", "Weapon", weight=5, ammo=["CLIP"]),
             item("CLIP", "Ammo", capacity=10, damage=30, range=40, accuracy=90,
                  fire_ticks=100, damage_type="DAMAGETYPE_LASER_BEAM"),
             item("FAST", "Weapon", weight=8, ammo=["FAST_CLIP"]),
             item("FAST_CLIP", "Ammo", capacity=20, damage=40, range=30, accuracy=70,
                  fire_ticks=20, damage_type="DAMAGETYPE_ARMOR_PIERCING"),
             item("AEQUIPMENTTYPE_DEVASTATOR_CANNON", "Weapon", weight=8, damage=70,
                  range=50, accuracy=75, fire_ticks=160, capacity=34, recharge=1,
                  damage_type="DAMAGETYPE_DISRUPTOR_BEAM", modifiers={"TERRAIN": 100}),
             item("AEQUIPMENTTYPE_TOXIGUN", "Weapon", weight=5,
                  ammo=["AEQUIPMENTTYPE_TOXIGUN_B-CLIP"]),
             item("AEQUIPMENTTYPE_TOXIGUN_B-CLIP", "Ammo", capacity=16, damage=65,
                  range=33, accuracy=40, fire_ticks=32, damage_type="DAMAGETYPE_TOXIN_B", modifiers={"TERRAIN": 25}),
             item("SCANNER", "MotionScanner"), item("MED", "MediKit"),
             item("SMOKE", "Grenade", damage_type="DAMAGETYPE_SMOKE"),
             item("GRENADE", "Grenade", damage=50, explosive=1, damage_type="DAMAGETYPE_EXPLOSIVE"),
             item("AEQUIPMENTTYPE_VORTEX_MINE", "Grenade", damage=150, explosive=1,
                  damage_type="DAMAGETYPE_EXPLOSIVE")]
    for slot in policy.ARMOR_SLOTS:
        items += [item("LIGHT_" + slot, "Armor", slot=slot, weight=2, armor=30),
                  item("PROTECT_" + slot, "Armor", slot=slot, weight=10, armor=70)]
    items += [item("FLIGHT", "Armor", flight=1, weight=12, armor=35)]
    return {e["id"]: e for e in items}


def roster(n=6):
    return [dict(id=f"A{i}", base="B", home="B", vehicle="V", speed=90-i, strength=30+i,
                 accuracy=70+i, kit=[]) for i in range(n)]


def encode_items(cat):
    return "|".join(e["id"] + ":" + ":".join(
        f"{k}=" + ("+".join(f"{a}~{b}" for a, b in v.items()) or "-" if isinstance(v, dict)
                   else "+".join(v) or "-" if isinstance(v, list) else str(v))
        for k, v in e.items() if k != "id") for e in cat.values())


def encode_roster(agents):
    return "|".join(r["id"] + ":" + ":".join(f"{k}={v}" for k, v in r.items()
                   if k not in ("id", "kit")) + ":kit=" + ("+".join(
                       f"{e['id']}~{e['slot']}~{e['payload']}~{e['rounds']}~{e['armor']}"
                       for e in r["kit"]) or "-") for r in agents)


class FakeDriver:
    def __init__(self, cat=None, agents=None, lie=False, refuse=False):
        self.cat = deepcopy(cat or catalog())
        self.agents = deepcopy(agents or roster())
        self.selected = self.agents[0]
        self.h = self
        self.events, self.sent = [], []
        self.lie, self.refuse = lie, refuse

    def say(self, msg):
        self.events.append(msg)

    def gs(self, query):
        if query == "equipment_catalog":
            return dict(purchase_base="B", difficulty="0", detail=encode_items(self.cat))
        if query == "loadout_agents":
            return dict(selected_vehicle="V", detail=encode_roster(self.agents))
        if query == "funds":
            return dict(balance="100000")
        if query == "aequip_items":
            return dict(detail="|".join(f"{e['name']}:id={i}:count={e['stores'].get('B', 0)}"
                        for i, e in self.cat.items()))
        raise AssertionError(query)

    def send(self, line):
        self.sent.append(line)
        bits = line.split()
        if bits[0] == "control":
            return "OK"
        verb, ident = bits[1:3]
        if verb == "aequip_select":
            self.selected = next(r for r in self.agents if r["id"] == ident)
            return "OK selected"
        if self.refuse:
            return "ERR no free slot"
        if self.lie:
            return "OK equipped"
        kit = self.selected["kit"]
        e = self.cat[ident]
        if verb == "aequip_unequip":
            old = next(k for k in kit if k["id"] == ident)
            kit.remove(old)
            e["stores"]["B"] += old["rounds"] if e["kind"] == "Ammo" else 1
            if old["payload"] != "-":
                self.cat[old["payload"]]["stores"]["B"] += old["rounds"]
        elif verb == "aequip_reload":
            gun = next(k for k in kit if k["id"] == ident)
            ammo = self.cat[bits[3]]
            if gun["payload"] != "-":
                self.cat[gun["payload"]]["stores"]["B"] += gun["rounds"]
            gun.update(payload=ammo["id"], rounds=ammo["capacity"])
            ammo["stores"]["B"] -= ammo["capacity"]
        elif verb == "aequip_equip":
            slot = e["slot"] if e["kind"] == "Armor" else "General"
            if e["kind"] == "Weapon":
                slot = "RightHand" if not any(k["slot"] == "RightHand" for k in kit) else "LeftHand"
            payload, rounds = "-", e["capacity"]
            if e["ammo"]:
                payload = e["ammo"][-1]
                rounds = self.cat[payload]["capacity"]
                self.cat[payload]["stores"]["B"] -= rounds
            e["stores"]["B"] -= rounds if e["kind"] == "Ammo" else 1
            kit.append(dict(id=ident, slot=slot, payload=payload, rounds=rounds, armor=e["armor"]))
        else:
            raise AssertionError(line)
        return "OK"

    def ok(self, line):
        return self.send(line)


def run_pass(d, mission="base_defence"):
    with patch.object(oa_play, "_open_equip_screen", return_value=True), \
            patch.object(oa_play, "return_to_city"), patch.object(oa_play, "buy_named"):
        return policy.prepare_loadouts(d, mission)


def test_roles_follow_squad_size_stats_and_defence():
    for size in range(1, 25):
        assigned = policy.assign_roles(roster(size), "ufo_recovery")
        assert len(assigned) == size and "assault" in assigned.values()
        assert assigned.get("A0") == ("scout" if size > 1 else "assault")
    assert "heavy" not in policy.assign_roles(roster(), "base_defence").values()
    assert set(policy.assign_roles(roster(), "ufo_recovery").values()) == {
        "scout", "support", "heavy", "assault"}


def test_runtime_stats_choose_flight_and_protection_without_sets():
    cat = catalog()
    plans = policy.plan_loadouts(cat, roster(), "ufo_recovery")
    scout = next(p for p in plans if p.role == "scout")
    assault = next(p for p in plans if p.role == "assault")
    assert scout.armor["Body"] == "FLIGHT" and scout.armor["Helmet"] == "LIGHT_Helmet"
    assert scout.weapon == "RIFLE" and scout.extras["SCANNER"] == 1
    assert all(i.startswith("PROTECT_") for i in assault.armor.values())
    assert assault.weapon == "FAST"  # firing efficiency, not raw damage
    cat["LIGHT_Body"]["armor"] = 100  # modded values change the ranking at runtime
    assert next(p for p in policy.plan_loadouts(cat, roster(), "ufo_recovery")
                if p.role == "assault").armor["Body"] == "LIGHT_Body"


def test_dimension_doctrine_is_research_gated_and_carries_more_ammo():
    cat = catalog()
    for e in cat.values():
        if "TOXIGUN" in e["id"]:
            e["research"] = e["usable"] = 0
    locked = policy.catalog_from_reply(dict(detail=encode_items(cat)))
    assert all(p.weapon != "AEQUIPMENTTYPE_TOXIGUN" for p in policy.plan_loadouts(
        locked, roster(), "alien_dimension"))
    assert not any(p.gaps for p in policy.plan_loadouts(locked, roster(), "alien_dimension")
                   if p.weapon), "the crossing waits for objective explosives, not for toxin"
    del locked["AEQUIPMENTTYPE_VORTEX_MINE"]
    assert all(any("Vortex Mines" in g for g in p.gaps)
               for p in policy.plan_loadouts(locked, roster(), "alien_dimension"))
    normal = policy.plan_loadouts(catalog(), roster(), "ufo_recovery")
    alien = policy.plan_loadouts(catalog(), roster(), "alien_dimension", difficulty=4)
    assert all(p.weapon == "AEQUIPMENTTYPE_TOXIGUN" and p.clips == 7
               for p in alien if p.role != "heavy")
    heavy = next(p for p in alien if p.role == "heavy")
    assert heavy.weapon == "AEQUIPMENTTYPE_DEVASTATOR_CANNON"
    assert heavy.armor["Body"] == "FLIGHT"
    assert all(p.extras["AEQUIPMENTTYPE_VORTEX_MINE"] >= 2 for p in alien)
    assert max(p.clips for p in normal) < max(p.clips for p in alien)
    heavies = lambda mission: list(policy.assign_roles(roster(14), mission).values()).count("heavy")
    assert (heavies("alien_building"), heavies("alien_dimension")) == (2, 5)


def test_known_enemy_modifiers_and_terrain_affect_rankings():
    cat = catalog()
    cat["CLIP"]["modifiers"] = {"KNOWN_ALIEN": 0}
    cat["FAST_CLIP"]["modifiers"] = {"KNOWN_ALIEN": 200}
    immune = policy.weapon_rank(cat["RIFLE"], cat["CLIP"], "assault", "ufo_recovery",
                                ("KNOWN_ALIEN",))
    weak = policy.weapon_rank(cat["FAST"], cat["FAST_CLIP"], "assault", "ufo_recovery",
                              ("KNOWN_ALIEN",))
    assert immune[2] < weak[2]
    cat["FAST_CLIP"]["modifiers"]["TERRAIN"] = 0
    assert policy.weapon_rank(cat["FAST"], cat["FAST_CLIP"], "heavy", "ufo_recovery")[1] == 0


def test_no_incendiary_ammunition_even_for_the_heavy():
    # The heavy ranks by structural damage, which incendiary wins -- and it sets the building on fire.
    cat = catalog()
    del cat["AEQUIPMENTTYPE_DEVASTATOR_CANNON"]  # outranks both missiles; not what is under test
    cat["LAUNCHER"] = item("LAUNCHER", "Weapon", weight=9, ammo=["IN_MISSILE", "AP_MISSILE"])
    cat["IN_MISSILE"] = item("IN_MISSILE", "Ammo", capacity=1, damage=90, range=50, accuracy=60,
                             fire_ticks=60, explosive=1, damage_type="DAMAGETYPE_INCENDIARY",
                             modifiers={"TERRAIN": 200})
    cat["AP_MISSILE"] = item("AP_MISSILE", "Ammo", capacity=1, damage=80, range=50, accuracy=60,
                             fire_ticks=60, explosive=1, damage_type="DAMAGETYPE_EXPLOSIVE",
                             modifiers={"TERRAIN": 100})
    for mission in ("ufo_recovery", "alien_building", "base_defence"):
        for plan in policy.plan_loadouts(cat, roster(), mission):
            assert plan.ammo != "IN_MISSILE", (mission, plan.role, plan.weapon, plan.ammo)
    heavy = next(p for p in policy.plan_loadouts(cat, roster(), "ufo_recovery") if p.role == "heavy")
    assert heavy.weapon == "LAUNCHER" and heavy.ammo == "AP_MISSILE", (heavy.weapon, heavy.ammo)


def test_order_quantities_round_up_clips_account_for_pending_and_reserve():
    cat = catalog()
    for e in cat.values():
        e["stores"] = {"B": 0, "OTHER_BASE": 10000}
    plan = policy.Loadout("A0", "assault", "ufo_recovery", "B", weapon="RIFLE", ammo="CLIP", clips=3)
    cat["CLIP"]["incoming"] = {"B": 11}
    orders = policy.purchase_orders([plan], roster(1), cat, "B", 41000)
    assert orders == {"RIFLE": 1, "CLIP": 2}
    assert sum(cat[i]["price"] * n for i, n in orders.items()) <= 1000
    assert policy.purchase_orders([plan], roster(1), cat, "B", 40000) == {}
    orders = policy.purchase_orders([plan], roster(1), cat, "B", 40200)
    assert sum(cat[i]["price"] * n for i, n in orders.items()) <= 200
    cat["RIFLE"]["incoming"] = {"B": 1}
    cat["CLIP"]["incoming"] = {"B": 30}
    assert policy.purchase_orders([plan], roster(1), cat, "B", 100000) == {}


def test_refit_verifies_every_slot_and_handles_ok_without_effect():
    d = FakeDriver()
    result = run_pass(d, "alien_dimension")
    assert result["ready"] and result["verified"] == 6 and result["gained"] == 6, d.events
    assert any("[loadout-verified]" in e for e in d.events)
    result = run_pass(d, "alien_dimension")
    assert result["ready"] and result["gained"] == 0, "repeat pass is idempotent"
    for kwargs in ({"lie": True}, {"refuse": True}):
        d = FakeDriver(**kwargs)
        result = run_pass(d)
        assert not result["ready"] and result["verified"] == 0 and result["gained"] == 0
        assert not any("[loadout-verified]" in e for e in d.events)


def test_away_soldiers_are_not_selected_and_wrong_payload_fails_verification():
    d = FakeDriver()
    for r in d.agents:
        r["base"] = "-"
    result = run_pass(d)
    assert not result["ready"] and not any("aequip_select" in s for s in d.sent)
    plan = policy.Loadout("A0", "assault", "ufo_recovery", "B", weapon="RIFLE", ammo="CLIP", clips=1)
    row = roster(1)[0]
    row["kit"] = [dict(id="RIFLE", slot="General", payload="FAST_CLIP", rounds=10, armor=1)]
    assert any("loaded primary" in f for f in policy.verify_loadout(plan, row, catalog()))


def test_selected_vehicle_scope_and_every_crew_member():
    d = FakeDriver(agents=roster(26))
    d.agents[-1]["vehicle"] = "OTHER"
    with patch.object(oa_play, "_open_equip_screen", return_value=True), \
            patch.object(oa_play, "return_to_city"), patch.object(oa_play, "buy_named"):
        result = policy.prepare_loadouts(d, "ufo_recovery", vehicle="selected", agents=2)
    assert result["verified"] == 25 and result["ready"]
    assert not d.agents[-1]["kit"], "unselected crew must stay untouched"
    original = d.gs
    def gs(query):
        reply = original(query)
        if query == "loadout_agents":
            reply["selected_vehicle"] = "-"
        return reply
    d.gs = gs
    assert not policy.prepare_loadouts(d, vehicle="selected")["ready"]


def test_mission_swap_releases_old_ammo_and_verifies_new_payload():
    d = FakeDriver()
    first = run_pass(d, "base_defence")
    assert first["ready"]
    second = run_pass(d, "alien_dimension")
    assert second["ready"], d.events
    for plan in second["plans"]:
        row = next(r for r in d.agents if r["id"] == plan.agent)
        assert not policy.verify_loadout(plan, row, d.cat)
        assert not any(d.cat[e["id"]]["kind"] == "Ammo" and e["id"] != plan.ammo
                       for e in row["kit"])
    assert any("aequip_unequip" in command for command in d.sent)


def test_pending_orders_do_not_claim_readiness_or_strip_veterans():
    d = FakeDriver()
    assert run_pass(d)["ready"]
    old = deepcopy(d.agents[0]["kit"])
    # Dimension kit is researched and inbound, but has not physically arrived.
    for ident in ("AEQUIPMENTTYPE_TOXIGUN", "AEQUIPMENTTYPE_TOXIGUN_B-CLIP"):
        d.cat[ident]["stores"]["B"] = 0
        d.cat[ident]["incoming"]["B"] = 100
    result = run_pass(d, "alien_dimension")
    assert not result["ready"] and result["gained"] == 0
    primary = next(e for e in old if e["slot"] in policy.HANDS)
    assert primary in d.agents[0]["kit"], "working primary stays until replacement arrives"


def test_new_recruits_get_local_fallback_while_ideal_is_inbound():
    d = FakeDriver()
    for ident in ("AEQUIPMENTTYPE_TOXIGUN", "AEQUIPMENTTYPE_TOXIGUN_B-CLIP"):
        d.cat[ident]["stores"]["B"] = 0
        d.cat[ident]["incoming"]["B"] = 100
    result = run_pass(d, "alien_dimension")
    assert not result["ready"] and result["gained"] == 6
    assert all(any(e["slot"] in policy.HANDS and e["rounds"] > 0 for e in r["kit"])
               for r in d.agents)


def test_selected_squad_cannot_budget_another_soldiers_equipped_supply():
    cat = catalog()
    for e in cat.values():
        e["stores"] = {"B": 0}
    agents = roster(2)
    agents[1]["kit"] = [dict(id="RIFLE", slot="RightHand", payload="CLIP", rounds=30, armor=1)]
    plan = policy.Loadout("A0", "assault", "ufo_recovery", "B", weapon="RIFLE", ammo="CLIP", clips=3)
    assert policy.purchase_orders([plan], agents, cat, "B", 100000) == {"RIFLE": 1, "CLIP": 3}


class KitMarket:
    """Model TransactionControl's row reset and the two different buy/sell dialogs."""
    prices = {"Rifle": 800, "Scanner": 400, "Clip": 75}

    def __init__(self, refused):
        self.h = self
        self.kit_refused_on = {}
        self.refused = refused
        self.day = 1
        self.balance = 50000
        self.stock = Counter(Rifle=4, Scanner=3, Clip=5)
        self.incoming = Counter()
        self.pending = Counter()
        self.attempts = Counter()
        self.stage = "CityView"
        self.dialog = None

    def gs(self, query):
        return {"funds": {"balance": str(self.balance)}, "time": {"day": str(self.day)}}[query]

    def status(self):
        return oa_play.Status(self.stage, 640, 480, "")

    def say(self, message):
        pass

    def click_id(self, cid, st):
        if cid in ("BUTTON_AGENTS", "BUTTON_VEHICLES"):
            self.stage = "BuyAndSellScreen"
        elif cid == "BUTTON_OK":
            if self.stage == "BaseScreen":
                self.stage = "CityView"
            elif self.pending:
                self.stage, self.dialog = "MessageBox", "confirm"
            else:
                self.stage = "BaseScreen"
        else:
            raise AssertionError(cid)
        return True

    def escape_key(self):
        if self.stage == "BuyAndSellScreen":
            self.click_id("BUTTON_OK", self.status())

    def key(self, key):
        assert key == "Return" and self.stage == "MessageBox"
        if self.dialog == "refusal":
            self.stage = "BuyAndSellScreen"
        else:
            for name, quantity in self.pending.items():
                self.balance -= self.prices[name] * quantity
                self.stock[name] -= quantity
                self.incoming[name] += quantity
            self.pending.clear()
            self.stage = "BaseScreen"
        self.dialog = None

    def send(self, command):
        if command == "control BUTTON_NO2" and self.dialog == "confirm":
            self.pending.clear()
            self.stage, self.dialog = "BaseScreen", None
            return "OK clicked BUTTON_NO2"
        # The live refusal hides both LIST and TEXT_FUNDS until acknowledged.
        if self.dialog == "refusal":
            return f'ERR unknown control "{command.split()[1]}"'
        if command == "controls LIST":
            return "OK parent=LIST items=4 " + " ".join(
                f"{i}:ROW:text={name}" for i, name in enumerate([*self.prices, "Clip"]))
        if command == "control TEXT_FUNDS get":
            cost = sum(self.prices[n] * q for n, q in self.pending.items())
            return f"OK TEXT_FUNDS text={self.balance - cost:,}"
        _, _, _, index, verb, *args = command.split()
        name = [*self.prices, "Clip"][int(index)]
        if verb == "get":
            return f"OK value={self.stock[name] - self.pending[name]} min=0 max=10"
        self.attempts[name] += 1
        if name in self.refused:
            self.stage, self.dialog = "MessageBox", "refusal"
        else:
            self.pending[name] = self.stock[name] - int(args[0])
        return f"OK LIST[{index}]/inner value={self.stock[name] - self.pending[name]}"

    def buy(self, category="BUTTON_AGENTS", **items):
        with patch.object(oa_play, "open_buysell", return_value=True), patch.object(oa_play.time, "sleep"):
            count = oa_play.buy_named(self, items, category=category)
        assert self.stage == "CityView"
        return count


def test_mixed_kit_order_keeps_both_sides_of_refused_row():
    d = KitMarket({"Scanner"})
    assert d.buy(Rifle=2, Scanner=1, Clip=7) == 2
    assert d.balance == 48025
    assert d.incoming == {"Rifle": 2, "Clip": 5}
    assert d.stock == {"Rifle": 2, "Scanner": 3, "Clip": 0}


def test_first_row_refused_and_linked_clip_rows():
    d = KitMarket({"Rifle"})
    assert d.buy(Rifle=1, Clip=2) == 1
    assert d.balance == 49850 and d.incoming == {"Clip": 2}
    assert d.stock == {"Rifle": 4, "Scanner": 3, "Clip": 3}


def test_mixed_kit_order_preserves_reserve():
    d = KitMarket({"Rifle"})
    d.balance = 40149
    assert d.buy(Rifle=1, Clip=2) == 0
    assert d.balance == 40149 and not d.incoming and d.stock["Clip"] == 5
    d.balance += 1
    assert d.buy(Rifle=1, Clip=2) == 1
    assert d.balance == 40000 and d.incoming == {"Clip": 2}


def test_wholly_unavailable_kit_and_daily_retry():
    d = KitMarket({"Rifle", "Scanner"})
    d.stock["Clip"] = 0
    before = d.stock.copy()
    for _ in range(2):
        assert d.buy(Rifle=1, Scanner=1, Clip=2) == 0
        assert d.balance == 50000 and not d.incoming and d.stock == before
    assert d.attempts == {"Rifle": 1, "Scanner": 1}
    d.day += 1
    d.refused.clear()
    assert d.buy(Rifle=1) == 1
    assert d.balance == 49200 and d.incoming == {"Rifle": 1}


def test_refused_vehicle_order_returns_to_city_without_charge():
    for order in (dict(Rifle=1), dict(Rifle=1, Scanner=1), dict(Scanner=1, Clip=1)):
        d = KitMarket({"Rifle", "Clip"})
        assert d.buy(category="BUTTON_VEHICLES", **order) == 0  # also asserts CityView
        assert d.balance == 50000 and not d.incoming


def test_named_buyer_uses_each_quantity_and_cancels_unknown_preview():
    from unittest.mock import Mock
    for preview, commit, balance, expected in (("OK text=41000", True, 41000, 2),
                                               ("OK text=41000", True, 42000, 2),
                                               ("OK text=41000", True, 50000, 0),
                                               ("OK text=39999", False, 50000, 0),
                                               ("ERR absent", False, 50000, 0)):
        d = Mock()
        d.h.gs.side_effect = [{"balance": "50000"}, {"day": "1"}, {"balance": str(balance)}]
        def send(command):
            if command == "controls LIST":
                return "OK LIST 0:ROW:text=Rifle 1:ROW:text=Clip"
            if command == "control TEXT_FUNDS get":
                return preview
            if command.endswith(" get"):
                return "OK value=0 min=-100 max=100"
            return "OK"
        d.h.send.side_effect = send
        with patch.object(oa_play, "open_buysell", return_value=True), \
                patch.object(oa_play, "close_buysell", return_value=True) as close, \
                patch.object(oa_play.time, "sleep"):
            count = oa_play.buy_named(d, {"AEQUIPMENTTYPE_RIFLE": 2, "AEQUIPMENTTYPE_CLIP": 5})
        d.h.send.assert_any_call("control LIST item 0 set -2")
        d.h.send.assert_any_call("control LIST item 1 set -5")
        close.assert_called_once_with(d, commit=commit)
        assert count == expected
        warned = any("differs from preview" in call.args[0] for call in d.say.call_args_list)
        assert warned == (balance == 42000)


def test_sell_named_keeps_the_existing_selling_path_working():
    from unittest.mock import Mock
    d = Mock()
    d.h.gs.return_value = {"balance": "50000"}
    d.h.send.side_effect = ["OK LIST 0:ROW:text=Stormdog_1", "OK value=0 max=4", "OK"]
    with patch.object(oa_play, "open_buysell", return_value=True), \
            patch.object(oa_play, "close_buysell") as close, patch.object(oa_play.time, "sleep"):
        assert oa_play.sell_named(d, ["Stormdog"], qty=1) == 1
    d.h.send.assert_any_call("control LIST item 0 set 1")
    close.assert_called_once_with(d, commit=True)


def test_damaged_planned_armor_does_not_verify_until_replaced():
    d = FakeDriver()
    assert run_pass(d)["ready"]
    row = d.agents[0]
    body = next(e for e in row["kit"] if e["slot"] == "Body")
    body["armor"] = 1
    plan = policy.plan_loadouts(d.cat, d.agents, "base_defence")[0]
    assert any("Body expected" in f for f in policy.verify_loadout(plan, row, d.cat))
    assert run_pass(d)["ready"]
    assert next(e for e in row["kit"] if e["slot"] == "Body")["armor"] == d.cat[body["id"]]["armor"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("all loadout tests passed")
