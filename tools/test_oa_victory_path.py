#!/usr/bin/env python3
"""Campaign gate chain decisions with fake harness replies; no game or state writes."""
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

import oa_command
import oa_play
import oa_victory


class ResearchDriver:
    def __init__(self, project="-", accepted=True):
        self.stage = "CityView"
        self.project = project
        self.accepted = accepted
        self.selected = None
        self.new_projects = 0
        self.h = Mock()
        self.h.gs.side_effect = self.gs
        self.h.send.side_effect = self.send
        self.h.control.side_effect = self.control
        self.say = Mock()
        self.shot = Mock()

    def status(self):
        return oa_play.Status(self.stage, 1280, 720, "")

    def wait_for(self, stage, *args):
        assert self.stage == stage
        return self.status()

    def gs(self, query):
        if query == "research_options":
            return {"lab": "LAB_1", "type": "engineering", "current": self.project,
                    "detail": "0=MANUFACTURE_BIO-TRANSPORT,done=0,big=0,running=0,affordable=1"}
        if query == "research":
            return {"labs_detail": "LAB_1:engineering:built:staff=2:skill=900:size=large:" +
                    ("idle" if self.project == "-" else self.project + "(100/35000)"),
                    "assignable": "1", "labs_busy": str(int(self.project != "-")),
                    "assignable_busy": str(int(self.project != "-"))}
        if query == "facilities":
            return {"base": "FACILITYTYPE_ADVANCED_WORKSHOP:0"}
        if query == "funds":
            return {"balance": "25000"}
        if query.startswith("topic "):
            return {"found": "1", "hidden": "0", "deps_satisfied":
                    str(int(query.endswith("BIO-TRANSPORT"))), "cost": "12000"}
        return {}

    def send(self, command):
        if "LABS set" in command:
            return "OK" if command == "control LIST_LARGE_LABS set 0" else "ERR end of list"
        return "OK"

    def control(self, name, op, value):
        if name in ("LIST_LARGE_LABS", "LIST_SMALL_LABS"):
            if name != "LIST_LARGE_LABS" or value != "0":
                raise oa_play.HarnessError("end of list")
        elif name == "LIST":
            self.selected = int(value)

    def click_id(self, name, st):
        if name == "BUTTON_SHOW_BASE":
            self.stage = "BaseScreen"
        elif name == "BUTTON_BASE_RES_AND_MANUF":
            self.stage = "ResearchScreen"
        elif name == "BUTTON_RESEARCH_NEWPROJECT":
            self.new_projects += 1
            self.stage = "ResearchSelect"
        elif name == "BUTTON_OK":
            if self.stage == "ResearchSelect":
                if self.accepted:
                    self.project = "MANUFACTURE_BIO-TRANSPORT"
                self.stage = "ResearchScreen"
            else:
                self.stage = "CityView"
        return True


def test_research_priorities_gate_craft_before_weapons_and_buildings_in_order():
    p = oa_play.PRIORITY_RESEARCH
    chain = ["DIMENSION_PROBE", "UFO_TYPE_3", "BIO-TRANSPORT", "UFO_TYPE_5", "EXPLORER",
             "UFO_TYPE_6", "RETALIATOR", "UFO_TYPE_9", "ANNIHILATOR"]
    indices = [p.index("RESEARCH_" + name) for name in chain]
    assert indices == sorted(indices)
    assert p.index("RESEARCH_ADVANCED_QUANTUM_PHYSICS_LAB") < min(indices)
    assert p.index("RESEARCH_ADVANCED_WORKSHOP") < min(indices)
    assert max(indices) < p.index("RESEARCH_DISRUPTOR_GUN")
    assert [t for t in p if t.startswith("RESEARCH_ALIEN_BUILDING_")] == [
        f"RESEARCH_ALIEN_BUILDING_{n}" for n in (4, 2, 6, 8, 0, 7, 1, 5, 3, 9)]
    assert len(p) == len(set(p))


def test_workshops_only_select_explicit_gate_projects_or_stay_idle():
    d = ResearchDriver()
    original = d.gs
    def gs(query):
        if query == "research_options":
            return {"type": "engineering", "current": "-", "detail":
                    "0=MANUFACTURE_DIMENSION_SHIFTER,done=0,big=0|"
                    "1=MANUFACTURE_DISRUPTOR_GUN,done=0,big=0|"
                    "2=MANUFACTURE_BIO-TRANSPORT,done=0,big=0"}
        return original(query)
    d.h.gs.side_effect = gs
    assert oa_play.pick_topic_rows(d) == [(2, "MANUFACTURE_BIO-TRANSPORT")]
    with patch.object(oa_play, "gate_craft_project", return_value=""), \
            patch.object(oa_play, "bio_module_project", return_value=""):
        assert oa_play.pick_topic_rows(d) == []
    with patch.object(oa_play, "return_to_city"), patch.object(oa_play.time, "sleep"):
        assert oa_play.assign_research(d)
    assert d.selected == 2
    assert d.new_projects == 1


def test_gate_manufacture_preflight_and_best_available():
    d = ResearchDriver()
    assert oa_play.gate_craft_project(d) == "MANUFACTURE_BIO-TRANSPORT"
    original = d.gs
    for query, reply in (
            ("interceptors", {"detail": "0:Bio:flying=1,shifter=1,crew=0"}),
            ("research", {"labs_detail": "LAB_1:engineering:built:MANUFACTURE_EXPLORER(10/55000)"}),
            ("facilities", {"base": "FACILITYTYPE_ADVANCED_WORKSHOP:3"}),
            ("funds", {"balance": "11999"}),
            ("topic MANUFACTURE_BIO-TRANSPORT", {"found": "1", "hidden": "1", "deps_satisfied": "1"}),
            ("topic MANUFACTURE_BIO-TRANSPORT", {"found": "1", "hidden": "0", "deps_satisfied": "0"})):
        d.h.gs.side_effect = lambda q, query=query, reply=reply: reply if q == query else original(q)
        assert oa_play.gate_craft_project(d) == "", query
    module = {"labs_detail": "LAB_1:engineering:built:MANUFACTURE_BIO-TRANSPORT_MODULE(5/4000)"}
    d.h.gs.side_effect = lambda q: module if q == "research" else original(q)
    assert oa_play.gate_craft_project(d) == "MANUFACTURE_BIO-TRANSPORT"
    def all_available(q):
        if q.startswith("topic "):
            return {"found": "1", "hidden": "0", "deps_satisfied": "1", "cost": "12000"}
        return original(q)
    d.h.gs.side_effect = all_available
    assert oa_play.gate_craft_project(d) == "MANUFACTURE_ANNIHILATOR"


def test_manufacture_never_restarts_or_discards_a_busy_project():
    for project in ("MANUFACTURE_BIO-TRANSPORT", "MANUFACTURE_DISRUPTOR_ARMOR"):
        d = ResearchDriver(project)
        with patch.object(oa_play.time, "sleep"):
            assert not oa_play.manufacture(d)
        assert d.new_projects == 0
        assert d.project == project
    for accepted in (True, False):
        d = ResearchDriver(accepted=accepted)
        with patch.object(oa_play.time, "sleep"):
            assert oa_play.manufacture(d) is accepted
        assert d.new_projects == 1
        if accepted:
            d.h.control.assert_any_call("MANUFACTURE_QUANTITY_SLIDER", "set", "1")


def test_manufacture_filters_small_labs_running_projects_and_unaffordable_rows():
    for flag in ("big=1", "running=1", "affordable=0"):
        d = ResearchDriver()
        original = d.gs
        def gs(query):
            result = original(query)
            if query == "research_options":
                result["detail"] = "0=MANUFACTURE_BIO-TRANSPORT,done=0,big=0,running=0,affordable=1," + flag
            return result
        d.h.gs.side_effect = gs
        with patch.object(oa_play.time, "sleep"):
            assert not oa_play.manufacture(d)
        assert d.new_projects == 0


def test_unreadable_current_project_never_looks_idle():
    d = Mock()
    for reply in ("ERR missing control", "OK missing-text-field"):
        d.h.send.return_value = reply
        assert oa_play.current_project(d)
    d.h.send.return_value = "OK TEXT_CURRENT_PROJECT text=No_Project"
    assert oa_play.current_project(d) == ""


def test_facility_preflight_counts_pending_construction_and_checks_funds():
    want = "FACILITYTYPE_ADVANCED_QUANTUM_PHYSICS_LAB"
    for base, funds in ((want + ":8", "100000"), (want + ":0", "100000"), ("-", "24999")):
        d = portal_driver("")
        d.h.gs.side_effect = lambda q: {"facilities": {"base": base, "offer": "0=" + want,
                                                      "costs": want + "=25000"},
                                       "funds": {"balance": funds}}.get(q, {})
        assert not oa_play.build_facility(d, want)
        d.click_id.assert_not_called()


# The base of a recorded campaign on day 15: 32 tiles, and floor for only one 2x2 room.
BASE_FLOOR = "/".join(["#" * 8] * 2 + ["." * 8] * 4 + ["#" * 8] * 2)
BASE_ROOMS = ("ACCESS_LIFT:0:2:1|TRAINING_AREA:1:2:1|STORES:4:2:1|LIVING_QUARTERS:5:2:1|"
              "ALIEN_CONTAINMENT:6:2:1|QUANTUM_PHYSICS_LAB:7:2:1|ALIEN_CONTAINMENT:1:3:1|"
              "MEDICAL_BAY:2:3:1|BIOCHEMISTRY_LAB:3:3:1|VEHICLE_REPAIR_BAY:4:4:2|WORKSHOP:7:4:1|"
              "PSI-GYM:2:5:1|STORES:3:5:1|LIVING_QUARTERS:6:5:1")


def base_info(rooms=BASE_ROOMS, built=""):
    return {"floor": BASE_FLOOR, "rooms": rooms, "base": built}


def test_advanced_labs_take_free_floor_then_the_cheapest_rooms():
    sites = oa_play.lab_sites(base_info())
    assert sites[0] == (0, (0, 4), [])
    # With the first lab standing there, the next one costs the Psi-Gym and a store.
    rooms = BASE_ROOMS + "|ADVANCED_QUANTUM_PHYSICS_LAB:0:4:2"
    loss, corner, gone = oa_play.lab_sites(base_info(rooms))[0]
    assert corner == (2, 4) and gone == [("PSI-GYM", 2, 5), ("STORES", 3, 5)]
    # The small workshop may go once the advanced one is finished, not while it is being built.
    rooms += "|ADVANCED_WORKSHOP:2:4:2"
    rooms = rooms.replace("PSI-GYM:2:5:1|STORES:3:5:1|", "")
    workshop = (6, 3), [("WORKSHOP", 7, 4)]
    for days, offered in ((3, False), (0, True)):
        found = [site[1:] for site in
                 oa_play.lab_sites(base_info(rooms, f"FACILITYTYPE_ADVANCED_WORKSHOP:{days}"))]
        assert (workshop in found) == offered, days


def test_small_rooms_leave_the_floor_for_the_advanced_labs():
    free = oa_play.small_room_sites(base_info())
    assert free and not {(0, 4), (1, 4), (0, 5), (1, 5), (2, 4), (3, 4)} & set(free)
    taken = oa_play.floor_plan(base_info())[1]
    assert not set(free) & set(taken) and all(2 <= y <= 5 for _, y in free)


def test_fighters_only_attack_what_they_can_bring_down():
    ufo = "{0}:VEHICLETYPE_ALIEN_{1}:{2},50,6:hp={3}/900:shield=0:speed=8:target=-:crash={4}"
    ship = ufo.format("V1", "ASSAULT_SHIP", 10, 850, 200)      # needs 650
    transporter = ufo.format("V2", "TRANSPORTER", 40, 400, 150)  # needs 250
    hurt = ufo.format("V3", "ASSAULT_SHIP", 10, 350, 200)      # needs 150
    scout = ufo.format("V4", "SCOUT", 10, 120, 35)             # needs 85
    probe = ufo.format("V5", "PROBE", 10, 80, 15)              # needs 65
    for ufos, fighters, target, wing in (
            ([ship], 8, None, 0), ([ship, transporter], 8, "V2", 7), ([transporter], 6, None, 0),
            ([ship, hurt], 6, None, 0), ([ship, hurt], 7, "V3", 7), ([scout], 4, "V4", 4),
            ([probe], 3, "V5", 3)):
        d = Mock()
        d.status.return_value = oa_play.Status("CityView", 1280, 720, "")
        d.h.display_size.return_value = (1280, 720)
        d.h.screen_craft.return_value = [(640, 360, False)]
        replies = {"interceptors": {"detail": "|".join(
            f"{i}:Bike:flying=1,armed=1,crew=0,id=B{i},x=10,y=50" for i in range(fighters))},
            "airspace": {"ufos": "|".join(ufos)}, "selected": {"mission": "AttackVehicle"}}
        d.h.gs.side_effect = lambda q: replies.get(q, {"centred": "1"})
        with patch.object(oa_play, "select_wing", return_value=True) as select, \
                patch.object(oa_play.time, "sleep"):
            assert oa_play.intercept_ufos(d) == (target is not None), ufos
        if target:
            assert len(select.call_args.args[1]) == wing
            assert any(c.args == (f"centre_on_ufo {target}",) for c in d.h.gs.call_args_list)
        else:
            select.assert_not_called()


def test_vacancies_count_the_large_lab_once_it_stands():
    small = "LAB_0:physics:built:staff=3:skill=240:size=small:idle"
    large = "LAB_1:physics:built:staff=4:skill=300:size=large:RESEARCH_X(1/2)"
    assert oa_play.lab_vacancies(small) == {"physics": 2}
    assert oa_play.lab_vacancies(small + "|" + large) == {"physics": 6}
    assert oa_play.lab_vacancies(large + "|" + small) == {"physics": 6}
    assert oa_play.lab_vacancies(large.replace(":built:", ":unbuilt:")) == {}


def test_workshop_makes_one_bio_transport_module():
    module = "MANUFACTURE_BIO-TRANSPORT_MODULE"
    for replies, want in (
            ({}, module),
            ({"interceptors": {"detail": "0:V:flying=1,bio=20"}}, ""),
            ({"interceptors": {"detail": "0:V:flying=1,bio=0"}}, module),
            ({"stores": {"vehicle_top": "VEQUIPMENTTYPE_BIO-TRANSPORT_MODULEx1"}}, ""),
            ({"research": {"labs_detail": f"LAB_2:engineering:built:{module}(5/4000)"}}, "")):
        d = Mock()
        d.h.gs.side_effect = lambda q: replies.get(q, {})
        assert oa_play.bio_module_project(d) == want, replies


def portal_driver(detail):
    d = Mock()
    d.status.return_value = oa_play.Status("CityView", 1280, 720, "")
    d.click_id.return_value = True
    d.h.gs.side_effect = lambda q: {
        "interceptors": {"detail": detail},
        "selected": {"with_soldier": "6", "selected": "1"},
        "alien_buildings": {"current_city": "CITYMAP_HUMAN"},
        "centre_on_portal": {"centred": "1", "at": "400,300,0"},
        "owned_craft_rows": {"detail": "0=120,650,1|1=156,650,1|2=192,650,1"},
    }.get(q, {})
    return d


def test_portal_selects_crewed_gate_craft_and_waits_for_view():
    detail = ("0:Valk:flying=1,shifter=0,crew=6,city=CITYMAP_HUMAN|"
              "1:Bio:flying=1,shifter=1,crew=0,city=CITYMAP_HUMAN|"
              "2:Explorer:flying=1,shifter=1,crew=6,city=CITYMAP_HUMAN,transit=0,ui=2")
    d = portal_driver(detail)
    with patch.object(oa_play.time, "sleep"), \
            patch.object(oa_play, "prepare_loadouts", return_value={"ready": True}) as prep, \
            patch.object(oa_play, "wait_for_dimension", return_value=False) as wait:
        assert not oa_play.goto_portal(d)  # Order accepted is not an arrival receipt.
    assert [(c.args, c.kwargs) for c in d.h.click_xy.call_args_list] == [
        ((192, 650), {"button": "right"}), ((192, 650), {})] * 2
    prep.assert_called_once_with(d, "alien_dimension", vehicle="selected")
    d.h.ok.assert_called_once_with("click 400 300 right")
    wait.assert_called_once_with(d, "CITYMAP_ALIEN")
    d = portal_driver("0:Bio:flying=1,shifter=1,crew=0")
    with patch.object(oa_play.time, "sleep"):
        assert not oa_play.goto_portal(d)
    d.h.click_xy.assert_not_called()
    d.h.ok.assert_not_called()


def test_portal_refuses_to_order_a_group_and_can_return_an_empty_gate_craft():
    d = portal_driver("0:Bio:flying=1,shifter=1,crew=6,city=CITYMAP_HUMAN")
    original = d.h.gs.side_effect
    d.h.gs.side_effect = lambda q: {"selected": "2", "with_soldier": "6"} if q == "selected" else original(q)
    with patch.object(oa_play.time, "sleep"):
        assert not oa_play.goto_portal(d)
    d.h.ok.assert_not_called()
    d = portal_driver("0:Bio:flying=1,shifter=1,crew=0,city=CITYMAP_ALIEN")
    original = d.h.gs.side_effect
    def gs(q):
        if q == "alien_buildings":
            return {"current_city": "CITYMAP_ALIEN"}
        if q == "selected":
            return {"selected": "1", "with_soldier": "0"}
        return original(q)
    d.h.gs.side_effect = gs
    with patch.object(oa_play.time, "sleep"), patch.object(oa_play, "wait_for_dimension", return_value=True):
        assert oa_play.goto_portal(d, "CITYMAP_HUMAN")
    d.h.ok.assert_called_once_with("click 400 300 right")


def test_portal_does_not_reorder_a_craft_already_across_or_in_transit():
    for flags in ("city=CITYMAP_ALIEN,transit=0", "city=CITYMAP_HUMAN,transit=1",
                  "city=CITYMAP_HUMAN,transit=0,portal=1"):
        d = portal_driver("0:Bio:flying=1,shifter=1,crew=6," + flags)
        with patch.object(oa_play, "wait_for_dimension", return_value=True) as wait:
            assert oa_play.goto_portal(d)
        wait.assert_called_once_with(d, "CITYMAP_ALIEN")
        d.h.click_xy.assert_not_called()
        d.h.ok.assert_not_called()


def test_portal_uses_stable_craft_id_and_scrolls_to_its_actual_icon():
    d = portal_driver("8:Bio:flying=1,shifter=1,crew=6,city=CITYMAP_HUMAN,id=VEHICLE_42")
    original = d.h.gs.side_effect
    row = ["VEHICLE_42=900,650,0"]
    def gs(query):
        return {"detail": row[0]} if query == "owned_craft_rows" else original(query)
    d.h.gs.side_effect = gs
    d.live_rect.return_value = {"x": 100, "y": 600, "w": 430, "h": 24}
    def send(command):
        if command.endswith(" get"):
            return "OK SCROLL value=0 min=0 max=600"
        row[0] = "VEHICLE_42=315,650,1"
        return "OK"
    d.h.send.side_effect = send
    with patch.object(oa_play.time, "sleep"):
        assert oa_play.select_gate_craft(d, "CITYMAP_HUMAN")
    assert [(c.args, c.kwargs) for c in d.h.click_xy.call_args_list] == [
        ((315, 650), {"button": "right"}), ((315, 650), {})]
    d.h.send.assert_any_call("control OWNED_VEHICLE_LIST_SCROLL set 585")


def test_dimension_wait_observes_rollover_and_yields_to_battles():
    d = portal_driver("")
    d.h.gs.side_effect = [{"current_city": "CITYMAP_HUMAN"},
                          {"current_city": "CITYMAP_HUMAN"},
                          {"current_city": "CITYMAP_ALIEN"}]
    with patch.object(oa_play.time, "sleep"), patch.object(oa_play, "set_speed") as speed:
        assert oa_play.wait_for_dimension(d, "CITYMAP_ALIEN")
    assert d.h.gs.call_count == 3
    assert speed.call_count == 4
    d.status.return_value = oa_play.Status("BattleView", 1280, 720, "")
    assert not oa_play.wait_for_dimension(d, "CITYMAP_ALIEN")


def test_crew_chooses_gate_craft_even_when_an_ordinary_craft_has_the_squad():
    d = Mock()
    stage = [oa_play.Status("CityView", 1280, 720, "")]
    d.status.side_effect = lambda: stage[0]
    boarded = [False]
    def gs(q):
        if q == "centre_on_base":
            return {"centred": "1", "at": "400,300,0"}
        if q == "agents":
            return {"soldiers": "6"}
        if q == "interceptors":
            return {"detail": "0:Valk:flying=1,crew=6,shifter=0,pax=6,row=0|"
                    f"1:Bio:flying=1,crew={6 if boarded[0] else 0},shifter=1,pax=12,row=1"}
        return {}
    d.h.gs.side_effect = gs
    def select(x, y):
        st = stage[0]
        count = int(st.detail.split("selected_agents=", 1)[1].split("_", 1)[0]) + 1
        st.detail = st.detail.replace(f"selected_agents={count-1}_", f"selected_agents={count}_")
    d.h.click_xy.side_effect = select
    def ok(command):
        if command == "click 400 300 right":
            stage[0] = oa_play.Status("BuildingScreen", 1280, 720, "", detail=
                "selected_agents=0_boarding=300,80,0,6,1,1,0;300,250,1,12,1,1,1_"
                "soldier_rows=300,110,1,1,1,0;300,136,1,1,1,0;100,80,0,1,0,-1")
        if command == "up 300 250":
            boarded[0] = True
        return "OK"
    d.h.ok.side_effect = ok
    with patch.object(oa_play.time, "sleep"), patch.object(oa_play, "return_to_city"):
        assert oa_play.crew_transport(d) == 2
    d.h.ok.assert_any_call("up 300 250")
    assert boarded[0]
    assert [c.args for c in d.h.click_xy.call_args_list] == [(300, 110), (300, 136)]


def test_crew_waits_for_gate_craft_instead_of_falling_back_to_ordinary_transport():
    d = Mock()
    d.status.side_effect = [oa_play.Status("CityView", 1280, 720, ""),
                           oa_play.Status("BuildingScreen", 1280, 720, ""),
                           oa_play.Status("BuildingScreen", 1280, 720, "", detail=
                               "boarding=300,80,0,6,1,1_soldier_rows=100,80,0,1,0")]
    d.h.gs.side_effect = lambda q: {"interceptors": {"detail": "0:Bio:flying=1,shifter=1,crew=0,pax=12,row=-1"},
                                   "centre_on_base": {"centred": "1", "at": "400,300,0"}}.get(q, {})
    with patch.object(oa_play.time, "sleep"), patch.object(oa_play, "return_to_city"):
        assert oa_play.crew_transport(d) == 0
    d.h.click_xy.assert_not_called()


def test_raid_debrief_uses_final_objective_even_after_evacuation():
    for field, disabled, expected in (
            ("1", "0", oa_play.BattleOutcome.LOST),
            ("0", "1", oa_play.BattleOutcome.RESOLVED),
            ("1", None, oa_play.BattleOutcome.RETURNED)):
        d = Mock(battle_policy=None)
        d.status.return_value = oa_play.Status("BattleDebriefing", 1280, 720, "")
        report = {"mission_type": "raid_aliens", "player_won": field, "mine_alive": "4"}
        if disabled is not None:
            report["building_disabled"] = disabled
        d.h.gs.return_value = report
        result = oa_play.win_battle(d)
        assert result.outcome is expected
        assert result.survivors == 4 and result.mission_type == "raid_aliens"
        d.click_id.assert_called_once_with("BUTTON_OK", d.status.return_value)


def test_non_raid_debrief_uses_field_control():
    d = Mock(battle_policy=None)
    d.status.return_value = oa_play.Status("BattleDebriefing", 1280, 720, "")
    d.h.gs.return_value = {"mission_type": "ufo_recovery", "player_won": "1",
                           "building_disabled": "0"}
    assert oa_play.win_battle(d).won


def test_stalled_raid_never_banks_field_control_with_an_intact_objective():
    d = Mock(battle_policy=None)
    d.status.side_effect = [oa_play.Status("BattleView", 1280, 720, "")] * 18 + [
        oa_play.Status("BattleDebriefing", 1280, 720, "")]
    d.h.screen_craft.return_value = []
    d.h.gs.side_effect = lambda q: {"mission_type": "raid_aliens", "mode": "rt",
                                    "mine_alive": "6", "foes_alive": "1", "player_won": "1",
                                    "building_disabled": "0"} if q == "battle" else {}
    with patch.object(oa_play.time, "sleep"), patch.object(oa_play, "leave_battle") as leave:
        result = oa_play.win_battle(d)
    leave.assert_not_called()
    assert not result.won


def test_outnumbered_raid_reads_debrief_after_withdrawal():
    for disabled, expected in (("1", oa_play.BattleOutcome.RESOLVED),
                               ("0", oa_play.BattleOutcome.RETURNED)):
        d = Mock(battle_policy=None)
        d.status.side_effect = [oa_play.Status(stage, 1280, 720, "")
                                for stage in ("BattleView", "BattleDebriefing")]
        d.h.screen_craft.return_value = []
        def withdraw(driver, *_):
            driver.last_battle["withdrew"] = True
            return "left"
        reports = iter([{"mission_type": "raid_aliens", "mode": "rt", "mine_alive": "2",
                         "foes_alive": "12", "building_disabled": "0"}] + [
            {"mission_type": "raid_aliens", "mine_alive": "1", "building_disabled": disabled}])
        d.h.gs.side_effect = lambda q: next(reports) if q == "battle" else {}
        with patch.object(oa_play.time, "sleep"), patch.object(oa_command, "command_battle", withdraw):
            result = oa_play.win_battle(d)
        assert result.outcome is expected and result.withdrew and result.survivors == 1


def test_victory_retries_manufacture_and_waits_for_home_after_a_won_raid():
    with TemporaryDirectory() as tmp, ExitStack() as stack:
        v = oa_victory.Victory(Path(tmp), Path(tmp), 1234)
        v.say = Mock()
        v.d = portal_driver("")
        stack.enter_context(patch.object(oa_victory, "gate_craft_project", return_value="MANUFACTURE_BIO-TRANSPORT"))
        manufacture = stack.enter_context(patch.object(oa_victory, "manufacture", side_effect=[False, True]))
        for _ in range(2):
            v.last_endgame = 0
            assert not v.dimension_turn()
        assert manufacture.call_count == 2
        assert v.progress["gate_craft_manufacture_started"] == "MANUFACTURE_BIO-TRANSPORT"
        detail = "0:Bio:flying=1,shifter=1,crew=6,city=CITYMAP_ALIEN,transit=0,home=0"
        v.d.h.gs.side_effect = lambda q: {"alien_buildings": {"current_city": "CITYMAP_ALIEN", "raidable": "2"},
                                        "interceptors": {"detail": detail}}.get(q, {})
        won = oa_play.BattleResult(oa_play.BattleOutcome.RESOLVED)
        raid = stack.enter_context(patch.object(oa_victory, "raid_alien_building",
                                                side_effect=["loadout-not-verified", won]))
        speed = stack.enter_context(patch.object(oa_victory, "set_speed"))
        v.last_endgame = 0
        assert v.dimension_turn()
        assert v.last_battle_result is None and "returning_home" not in v.progress
        assert "alien_buildings_taken" not in v.progress
        v.last_endgame = 0
        assert v.dimension_turn()
        assert v.last_battle_result is won
        assert v.progress["returning_home"]
        assert v.progress["alien_buildings_taken"] == 1
        v.last_endgame = 0
        assert v.dimension_turn()
        assert raid.call_count == 2  # Never interrupt the automatic return with another raid.
        assert speed.call_count == 2
        detail = detail.replace("CITYMAP_ALIEN", "CITYMAP_HUMAN").replace("home=0", "home=1")
        v.d.h.gs.side_effect = lambda q: {"alien_buildings": {"current_city": "CITYMAP_HUMAN", "raidable": "0"},
                                        "interceptors": {"detail": detail}}.get(q, {})
        assert not v.dimension_turn()
        assert "returning_home" not in v.progress
        assert "squad_returned_home" in v.progress["milestones"]


def test_first_visit_unlocks_research_before_any_raid_is_available():
    with TemporaryDirectory() as tmp, patch.object(oa_victory, "goto_portal", return_value=True) as portal:
        v = oa_victory.Victory(Path(tmp), Path(tmp), 1234)
        v.d = portal_driver("0:Bio:flying=1,shifter=1,crew=14,city=CITYMAP_HUMAN,home=1")
        original = v.d.h.gs.side_effect
        city = {"current_city": "CITYMAP_HUMAN", "raidable": "0"}
        topic = {"deps_satisfied": "0", "complete": "0"}
        v.d.h.gs.side_effect = lambda q: {
            "alien_buildings": city, "topic RESEARCH_THE_ALIEN_DIMENSION": topic,
        }.get(q, original(q))

        assert v.dimension_turn()
        portal.assert_called_once_with(v.d)
        assert "crossed_to_alien_dimension" in v.progress["milestones"]

        # Back at home, do not keep crossing while the lab works on the first raid.
        topic["deps_satisfied"] = "1"
        assert not v.dimension_turn()
        assert portal.call_count == 1
        v.last_endgame = 0
        topic["complete"] = "1"
        city["raidable"] = "1"
        assert v.dimension_turn()
        assert portal.call_count == 2


def test_victory_pending_crossing_blocks_base_work_during_cooldown():
    with TemporaryDirectory() as tmp, patch.object(oa_victory, "set_speed"), \
            patch.object(oa_victory, "goto_portal", return_value=False) as portal:
        v = oa_victory.Victory(Path(tmp), Path(tmp), 1234)
        v.say = Mock()
        v.d = portal_driver("0:Bio:flying=1,shifter=1,crew=14,city=CITYMAP_HUMAN")
        original = v.d.h.gs.side_effect
        v.d.h.gs.side_effect = lambda q: {"current_city": "CITYMAP_HUMAN", "raidable": "1"} if q == "alien_buildings" else original(q)
        assert v.dimension_turn()
        assert v.progress["crossing_to"] == "CITYMAP_ALIEN"
        assert v.dimension_turn()
        assert portal.call_count == 1


def test_victory_return_order_is_retryable_if_not_already_in_progress():
    with TemporaryDirectory() as tmp, patch.object(oa_victory, "set_speed"), \
            patch.object(oa_victory, "goto_portal", return_value=False) as portal:
        v = oa_victory.Victory(Path(tmp), Path(tmp), 1234)
        v.say = Mock()
        v.d = portal_driver("0:Bio:flying=1,shifter=1,crew=6,city=CITYMAP_ALIEN,transit=0,portal=0")
        original = v.d.h.gs.side_effect
        v.d.h.gs.side_effect = lambda q: {"current_city": "CITYMAP_ALIEN", "raidable": "0"} if q == "alien_buildings" else original(q)
        for _ in range(2):
            v.last_endgame = 0
            assert v.dimension_turn()
        assert portal.call_count == 2
        portal.assert_called_with(v.d, "CITYMAP_HUMAN")


def test_alien_raid_delivers_squad_to_target_before_opening_raid_screen():
    d = Mock()
    stage = ["CityView"]
    landed = [False]
    d.status.side_effect = lambda: oa_play.Status(stage[0], 1280, 720, "", detail=
        "selected_agents=6_boarding=300,80,1,12,1,1")
    target = {"centred": "1", "building": "BUILDING_DIMENSION_GATE_GENERATOR", "victory": "1",
              "at": "400,300,0"}
    def gs(query):
        if query == "alien_buildings":
            return {"current_city": "CITYMAP_ALIEN"}
        if query == "centre_on_raidable":
            return target
        if query == "selected":
            return {"building": target["building"] if landed[0] else "-"}
        return {}
    d.h.gs.side_effect = gs
    def ok(command):
        if command == "click 400 300":
            landed[0] = True
        if command == "click 400 300 right":
            assert landed[0]
            stage[0] = "BuildingScreen"
        return "OK"
    d.h.ok.side_effect = ok
    def click(name, st):
        if name == "BUTTON_RAID":
            stage[0] = "BattleBriefing"
        return True
    d.click_id.side_effect = click
    won = oa_play.BattleResult(oa_play.BattleOutcome.RESOLVED)
    with patch.object(oa_play.time, "sleep"), patch.object(oa_play, "select_gate_craft", return_value=True), \
            patch.object(oa_play, "prepare_loadouts", return_value={"ready": True}), \
            patch.object(oa_play, "win_battle", return_value=won) as fight:
        assert oa_play.raid_alien_building(d) is won
    assert [c.args[0] for c in d.h.ok.call_args_list] == ["click 400 300", "click 400 300 right"]
    d.h.click_xy.assert_called_once_with(300, 80)
    fight.assert_called_once_with(d, budget_s=2400)


def test_victory_run_reaches_dimension_turn_through_city_turn():
    with TemporaryDirectory() as tmp, ExitStack() as stack:
        v = oa_victory.Victory(Path(tmp), Path(tmp), 1234)
        v.say = Mock()
        v.d = portal_driver("")
        v.d.status.side_effect = [oa_play.Status("CityView", 1280, 720, ""),
                                 oa_play.Status("VideoScreen", 1280, 720, "", "wingame2.smk"),
                                 oa_play.Status("VideoScreen", 1280, 720, "", "wingame2.smk")]
        stack.enter_context(patch.object(v, "start"))
        stack.enter_context(patch.object(v, "alive", return_value=True))
        stack.enter_context(patch.object(v, "bankrupt", return_value=False))
        stack.enter_context(patch.object(v, "save"))
        stack.enter_context(patch.object(oa_victory.time, "sleep"))
        dimension = stack.enter_context(patch.object(v, "dimension_turn", return_value=True))
        assert v.run(0.1) == 0
        dimension.assert_called_once()


def test_portal_loadout_failure_holds_departure_and_resumes_home_economy():
    d = portal_driver("0:Bio:flying=1,shifter=1,crew=6,city=CITYMAP_HUMAN")
    with patch.object(oa_play.time, "sleep"), \
            patch.object(oa_play, "prepare_loadouts", return_value={"ready": False}) as prep:
        assert not oa_play.goto_portal(d)
    assert d.loadout_blocked is True
    prep.assert_called_once_with(d, "alien_dimension", vehicle="selected")
    d.h.ok.assert_not_called()
    with TemporaryDirectory() as tmp:
        v = oa_victory.Victory(Path(tmp), Path(tmp), 1234)
        v.d = d
        v.last_endgame = 0
        v.progress["crossing_to"] = "CITYMAP_ALIEN"
        with patch.object(oa_victory, "goto_portal", return_value=False):
            assert not v.dimension_turn(), "home procurement must remain reachable"
        assert "crossing_to" not in v.progress


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("all victory path tests passed")


def test_an_armed_attack_is_cancelled_before_a_building_is_clicked():
    # An attack order left armed swallows the click, and the squad never opens the building.
    d, armed = Mock(raid_en_route=None, urgent_buildings=set()), [True]
    def send(command):
        if command == "control BUTTON_CLOSE click":
            armed[0] = False
        return "OK"
    d.h.send.side_effect = send
    d.h.gs.side_effect = lambda q: {"centre_on_base": {"centred": "1", "at": "400,300,0"},
                                    "interceptors": {"detail": "0:Valk:flying=1,crew=0,pax=6,row=0"},
                                    "agents": {"soldiers": "6"}}.get(q, {})
    d.status.return_value = oa_play.Status("CityView", 1280, 720, "")
    seen = []
    d.h.ok.side_effect = lambda command: seen.append((command, armed[0]))
    with patch.object(oa_play.time, "sleep"), patch.object(oa_play, "return_to_city"):
        oa_play.crew_transport(d)
    assert ("click 400 300 right", False) in seen


def test_a_soldier_is_selected_even_when_alone_in_his_squad():
    # BattleView::orderSelect: a click on the only soldier selected clears the selection.
    squads = {0: ["A", "B"], 1: ["C"]}
    selected, held, target = [], set(), None
    def send(command):
        verb, _, what = command.partition(" ")
        if what.startswith("SQUAD_"):
            selected[:] = squads[int(what.split("_")[1]) - 1]
        elif verb in ("keydown", "keyup"):
            (held.add if verb == "keydown" else held.discard)(what)
        return "OK"
    def click(x, y, button="left"):
        if "Left Ctrl" in held and button == "right":
            selected[:] = [u for u in selected if u != target]
        else:
            selected[:] = [] if selected == [target] else [target]
    d = Mock()
    d.h.send.side_effect, d.h.click_xy.side_effect = send, click
    commander = oa_command.Commander(d, "raid_aliens", 3)
    commander.manned = {0: 2, 1: 1}
    with patch.object(commander, "centre", return_value=(5, 5)), patch.object(oa_command.time, "sleep"):
        for target, squad in (("A", 0), ("B", 0), ("C", 1), ("C", 1)):
            commander.select({"id": target, "squad": squad, "at": (1, 1, 0)})
            assert selected == [target]


def test_a_raid_with_nothing_left_to_break_objectives_leaves():
    soldier = {"hp": 40, "max": 40, "gun": "AEQUIPMENTTYPE_MEGAPOL_LASER_SNIPER_GUN", "rounds": 9}
    charge = {**soldier, "nades": "AEQUIPMENTTYPE_MARSEC_HIGH_EXPLOSIVE~1"}
    launcher = {**soldier, "gun": oa_command.LAUNCHERS[0], "rounds": 1}
    hard, soft = (1, 1, 0, oa_command.SOFT_TILE + 1), (2, 2, 0, oa_command.SOFT_TILE)
    assert oa_command.spent(14, [soldier] * 3, [hard])
    assert not oa_command.spent(14, [soldier, charge], [hard])
    assert not oa_command.spent(14, [soldier, launcher], [hard])
    assert oa_command.spent(14, [soldier, {**launcher, "rounds": 0, "clips": 0}], [hard])
    assert not oa_command.spent(14, [soldier] * 3, [hard, soft])
    assert not oa_command.spent(14, [soldier] * 3, []), "objectives may still be unseen"
    assert not oa_command.spent(14, [soldier] * 7, [hard])


def test_a_building_sweep_is_left_when_it_starts_costing_soldiers():
    # Nobody the squad leaves behind stays in the building, so only an alien raid is worth losses.
    man = "A:1,1,0:hp={}:max=40:squad=0:gun=G:rounds=9"
    foe = "X:9,9,0:kind=AGENTTYPE_ANTHROPOD"
    def leaves(mission, hp, started, foes=foe, at_once=False):
        d = Mock(last_battle={})
        commander = oa_command.Commander(d, mission, started, at_once)
        replies = {"battle_squad": {"mine": man.format(hp), "foes": foes}, "fence 1": {"ticks": "1"},
                   "battle_abort": {"lost": "0"}}
        d.status.return_value = oa_play.Status("BattleDebriefing", 1280, 720, "")
        with patch.object(commander, "gs", side_effect=lambda q: replies.get(q, {})), \
                patch.object(commander, "run_for", return_value=True):
            return commander.step() == "left"
    assert not leaves("extermination", 40, 1), "an unhurt squad fights on"
    assert leaves("extermination", 19, 1), "badly wounded"
    assert leaves("extermination", 40, 2), "one is down"
    assert not leaves("extermination", 40, 2, foes="-"), "nobody is shooting at them"
    assert not leaves("raid_aliens", 40, 2), "the objectives still stand"
    assert leaves("extermination", 40, 1, foes="-", at_once=True)
