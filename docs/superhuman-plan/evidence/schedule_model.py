#!/usr/bin/env python3
"""Integrated schedule model for docs/superhuman-plan/08-integrated-schedule.md.

One deterministic day-by-day simulation (research and manufacture in hourly steps)
of cash, hires, beds, kit, ammunition, garrisons, sorties, research and the alien-building chain.
Standard library only.  Nothing here is a measurement: every date it prints is
arithmetic on the DATA block (read from the game data at develop 874a5700) and the
ASSUMPTION block (inputs nobody has measured yet).

    python3 schedule_model.py            # all tables used by the document
    python3 schedule_model.py --daily a  # day-by-day ledger of one variant (a, b or c)

Calendar: Day 1 starts at 12:00; Day N 00:00 is hour 24*(N-1); Mondays are Days 7, 14, ...
"""
import math
import sys
from copy import deepcopy

# --------------------------------------------------------------------------- DATA
# Values read from data/mods/base/base_gamestate (zip of XML) and code at 874a5700.
SALARY = {"sol": 600, "tech": 800}            # gamestate.xml agent_salary; fee = one salary (recruitscreen.cpp:520)
START_SOLDIERS, START_TECH = 10, 5            # gamestate.xml initial_agents (5 per technical class)
START_UPKEEP = 4700                           # facility_types.xml weeklyCost over initial_facilities + one lift
FAC = {                                       # facility_types.xml: cost, build midnights, weekly cost
    "LQ": (5000, 3, 300), "SS": (2000, 2, 200), "STORES": (1000, 2, 100),
    "QLAB": (10000, 5, 100), "AQPL": (25000, 8, 200), "AW": (12000, 9, 200), "ABL": (20000, 8, 200),
}
PSI_GYM_UPKEEP = 900                          # demolished on Day 1
LIFT_UPKEEP = 200
B2_PRICE = 20000                              # Warehouse Eight or Ten (min(w,8)*min(h,8)*2000, base.cpp)
SKILL = 80                                    # technician skill is 60..100 uniform; lab rate = sum of skills per hour
SEATS = {"small": 5, "large": 10}
# research.xml man_hours (class, hours, needs a large lab, prerequisites)
TOPICS = {
    "GATES":     ("phys", 5000, False, []),
    "MODULE":    ("bio", 9000, False, []),
    "PROP":      ("phys", 25000, False, ["E1"]),
    "ENERGY":    ("phys", 25000, False, ["E1"]),
    "CONTROL":   ("phys", 30000, False, ["E1"]),
    "AQPL_T":    ("phys", 16000, False, ["ANY_SYSTEM"]),
    "PROBE":     ("phys", 12000, False, ["PROP", "ENERGY", "CONTROL"]),
    "AW_T":      ("phys", 24000, False, ["PROBE"]),
    "UFO3":      ("phys", 12000, False, ["E3"]),
    "BIOTRANS":  ("phys", 18000, True, ["PROBE", "UFO3"]),
    "ALIEN_DIM": ("phys", 6000, False, ["XING"]),
    "AUTOPSY":   ("bio", 6000, False, ["SPEC"]),      # cheapest first-specimen topics: Hyperworm, Spitter or Popper autopsy, Brainsucker Pods
    "ABL_T":     ("bio", 16000, False, ["AUTOPSY"]),
}
CHAIN = ["Sleeping Chamber", "Food Chamber", "Alien Farm", "Maintenance Factory", "Incubator Chamber",
         "Control Chamber", "Spawning Chamber", "Organic Factory", "Megapod Chamber", "Dimension Gate Generator"]
for _k in range(10):                          # 30,000 + 2,000k in raid order; small lab allowed (no required_lab_size)
    TOPICS["BLDG%d" % _k] = ("bio", 30000 + 2000 * _k, False, ["ALIEN_DIM"] if _k == 0 else ["RAID%d" % (_k - 1)])
PRIORITY = {"phys": ["CONTROL", "PROP", "ENERGY", "PROBE", "AW_T", "AQPL_T", "UFO3", "BIOTRANS", "ALIEN_DIM", "GATES"],
            "bio": ["BLDG%d" % k for k in range(10)] + ["MODULE", "AUTOPSY", "ABL_T"]}
MODULE_MFG = (4000, 700)                      # MANUFACTURE_BIO-TRANSPORT_MODULE hours, cost
HULL_MFG = (35000, 12000)                     # MANUFACTURE_BIO-TRANSPORT hours, cost (large workshop)
HULL_PRICE = 34000                            # economy.xml VEHICLETYPE_BIOTRANS basePrice.  A craft sale pays the
                                              # current price and writes no stock (buyandsellscreen.cpp executeOrders),
                                              # so the weekly price rule never sees it (economyinfo.cpp); floor = half
# Market rows (economy.xml min, max).  A third-party row is re-rolled every Monday and at new game:
# stock = clamp(rand(0..avg+left), min, max) (economyinfo.cpp); bought out each week the mean is below.
MARKET = {  # name: (first week, mean units a week if bought out, minimum a week, unit price incl. first ammunition)
    "auto_cannon": (1, 27 / 7, 3, 1200 + 3 * 30),
    "plasma_gun":  (2, 3.5, 3, 1600 + 3 * 50),
    "heavy_launcher": (2, 2.25, 2, 800 + 6 * 40),
    "minilauncher": (3, 2.6, 2, 900 + 6 * 35),
    # a set needs five pieces from five independent rows, so sets a week = the smallest of five rolls
    "armour_set": (1, 8.03, 8, 1800),         # Megapol: each piece 8..24, mean 10.1; smallest of five 8.03
    "marsec_set": (2, 2.29, 2, 3700),         # Marsec: each piece 2..15, mean 4.8; smallest of five 2.29
}
OTHER_SUPPLY = {"AP grenade": (23.3, 20, 70), "Medi-kit": (5.5, 4, 250), "Hoverbike": (6.8, 4, 5000),
                "Janitor missile": (85.6, 50, 110), "Passenger Module": (5.1, 4, 400)}   # mean, minimum a week, price
GUNS, LAUNCHERS = ("auto_cannon", "plasma_gun"), ("heavy_launcher", "minilauncher")
# Ammunition rows (same Monday rule): first week, mean a week if bought out, minimum a week.
# "ap" = Auto Cannon AP clip (24 rounds) and Megapol Plasma Pod (42); "other" = Auto Cannon HE and IN clips.
AMMO = {"ap": ((1, 21.77, 20), (2, 18.14, 15)), "other": ((1, 21.77, 20), (1, 21.77, 20))}
START_CLIPS = {"ap": 2, "other": 4}           # the two starting Auto Cannons carry one AP, one HE and one IN clip each
CLIPS_WITH_GUN = 3                            # bought with every gun and already in its price
START_LETHAL_GUNS = 2                         # two of ten starters carry an Auto Cannon (initial_agent_equipment)
RECRUIT_KIT = 2 * 70 + 250 + 320              # 2 AP grenades, medi-kit, Lawpistol + 2 clips (stopgap); armour is extra
HIRE_ARRIVALS = {"sol": 2.29, "tech": 2.57}   # per day at start relations (organisations.xml attempts x chance)
HIRE_GONE = 0.33                              # CHANGE_HIREE_GONE, organisation.h
DAY1_SALES = 10830 + 4000 + 10000             # Stormdog (engine formula), Airguard x500, Elerium-115 x500
BIKE, ARRAY, JANITOR = 5000, 1200, 110
SPARE_CANNON = 500                            # each bought Hoverbike's 40mm cannon, replaced by the array
PASSENGER_MODULE = 400
# Objective breakers per alien-building raid, file 02 RS-31: Heavy Launcher HE missiles at 40 (raids 1, 2, 4, 5, 8, 9),
# 21 Marsec High Explosive at 800 (raids 3 and 6).  Raids 7 and 10 need none for tiles.
BREAKERS = [6 * 40, 11 * 40, 21 * 800, 15 * 40, 15 * 40, 21 * 800, 0, 15 * 40, 35 * 40, 0]
BREAKER_LAUNCHERS = 3 * 800                   # three carriers' launchers, bought once, for raid 1

# --------------------------------------------------------------------- ASSUMPTIONS
BASE = dict(
    name="a", opening=100000, funding=80000, cut_day=None, horizon=150,
    floor=20000, ops_reserve=10000,           # cash floor; sortie reserve
    burn_weeks=1.0, burn_weeks_other=1.5,     # Mondays of pay and upkeep a purchase must leave (income path / other)
    enforce_gate=True,                        # False = buy on the planned day whatever the cash (finds what breaks)
    e1_day=10, e3_day=12, spec_day=8,         # first manned recovery won, Transporter recovery won, first body
    loot_gross=30000, raid_overhead=3000, raids_per_week=2, cult_from_day=14, cult_until_day=None, cult_max=None,
    kia_cult=0.5, kia_recovery=1.0, kia_alien=1.5,
    sweeps_per_week=2, sweeps_from_day=3, kia_sweep=0.25, sweep_overhead=1000,   # alert sweeps by squad A (Wed, Sat)
    clips_per_sortie=1.0,                     # clips one soldier with a gun spends in one battle
    hull_price=HULL_PRICE,
    hire_luck=1.0, market="mean",             # mean | min
    launchers_count=True,                     # launchers arm garrisons (never loot raids)
    dilution=True, stations=2,                # original roster rule; False = engine today (soldiers first)
    garrison=lambda day: 8 if day < 15 else 10,
    garrison_lethal_from=14,                  # before this day a garrison only needs to be present and armoured
    squad_a=lambda day: 6 if day < 7 else 10, squad_b_from=21, squad_b=8, spares=2,
    bikes_day1=4, missiles_day1=50,             # the guaranteed minimum stock of each row
    air_week=lambda week: 5000 if week == 1 else 16000 if week == 2 else 27400 if week <= 5 else 15000,
    air_scale=1.0,
    air_strict=True,                          # False = on a Monday the air budget may use the next payroll's reserve
    quarters_with="ABL",                      # which 2x2 order brings base 2 its fourth and fifth Living Quarters
    qlabs_day=3, qlabs=False, abl=True, hull_line=True, hull_engineers=10, second_squad=True,
    prep_hours=48, react=3, raid_hours=10,    # per-building preparation; lab reaction; gate transit + battle
    alien_squad=16,
    on_cut={},                                # levers applied on the Monday funding is cut
)


def variant(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


VARIANTS = {
    "a": variant(name="a  ORIGINAL RULES (fix G4): 100,000 opening, 80,000 a week"),
    "b": variant(name="b  TODAY'S ENGINE: 180,000 opening, 10,000 a week", opening=180000, funding=10000),
    "c": variant(name="c  ORIGINAL RULES, funding cut at the third Monday (Day 21)", cut_day=21),
}
# Levers pulled when a variant is not feasible as designed (sections 6 and 7 of the document).
ADAPTED = {
    "b": dict(air_scale=0.5, bikes_day1=0, missiles_day1=0, raids_per_week=3),
    "c": dict(on_cut=dict(air_scale=0.25, raids_per_week=3)),
}


def need(g, techs, p):
    """Soldiers that must be present to field g after staff dilution (36 - 4 per station)."""
    if not p["dilution"]:
        return g
    budget = 36 - min(12, 4 * p["stations"])
    if g + techs <= budget:
        return g
    return math.ceil(g * techs / (budget - g))


class Sim:
    def __init__(self, p):
        self.p = p
        self.cash = p["opening"]
        self.t = 12
        self.sol = START_SOLDIERS
        self.guns, self.heavy = START_LETHAL_GUNS, 0
        self.bought = {k: 0 for k in MARKET}
        self.tech = {"B1": {"phys": 5, "bio": 5, "eng": 5}, "B2": {"phys": 0, "bio": 0, "eng": 0}}
        self.beds = {"B1": 30, "B2": 0}
        self.b2 = None                        # day bought
        self.b2_home = False                  # B2 quarters finished
        self.builds = []                      # (ready_day, kind, base)
        self.upkeep = START_UPKEEP
        self.labs = [dict(id="Q1", cls="phys", base="B1", seats=5, staff=5, large=False, topic=None, free=0),
                     dict(id="B1bio", cls="bio", base="B1", seats=5, staff=5, large=False, topic=None, free=0)]
        self.shop = [dict(id="WS", base="B1", seats=5, staff=5, large=False, job=None, prog=0, free=0)]
        self.queue = ["MOD", "MOD", "MOD"]
        self.prog = {k: 0 for k in TOPICS}
        self.done = {}
        self.flags = set()
        self.pool = dict(sol=HIRE_ARRIVALS["sol"], phys=HIRE_ARRIVALS["tech"], bio=HIRE_ARRIVALS["tech"],
                         eng=HIRE_ARRIVALS["tech"])
        self.kia_frac = 0.0
        self.pending = []                     # large facilities waiting for a 2x2
        self.busy_day = set()                 # days on which the sortie squad or its craft is booked
        self.alien_ready = {}
        self.hulls_sold = 0
        self.flow = {}
        self.rows, self.miles, self.log, self.breaks, self.daily = [], [], [], [], []
        self.min_cash = (self.cash, 1)
        self.day1 = {}
        self.pre = {}                         # staff hired ahead for a 2x2 facility under construction
        self.week_miles = []
        self.air_owed = self.air_owed_max = 0
        self.soft = []                        # garrison lethal shortfalls before the hard date
        self.kia_total = self.cult_total = 0
        self.clips = dict(START_CLIPS)        # clips in stores
        self.clips_bought = {"ap": 0, "other": 0}
        self.clips_used = {"ap": 0, "other": 0}
        self.sweeps_due = self.sweeps_flown = self.sweeps_late = 0

    # ------------------------------------------------------------ helpers
    @property
    def day(self):
        return self.t // 24 + 1

    def week(self):
        return (self.day - 7) // 7 + 2 if self.day >= 7 else 1

    def mile(self, name, cond=""):
        if name not in [m[0] for m in self.miles]:
            self.miles.append((name, self.day, self.t % 24, cond))
            self.week_miles.append(name)

    def pay(self, amount, tag):
        self.cash -= amount
        self.flow[tag] = self.flow.get(tag, 0) + amount
        if self.cash < self.min_cash[0]:
            self.min_cash = (self.cash, self.day)
        if self.cash < self.p["floor"] and not any(b[1] == "cash below floor" for b in self.breaks):
            self.breaks.append((self.day, "cash below floor", "%d after %s" % (self.cash, tag)))

    def earn(self, amount, tag):
        self.cash += amount
        self.flow[tag] = self.flow.get(tag, 0) - amount

    def techs(self, base):
        return sum(self.tech[base].values())

    def all_techs(self):
        return self.techs("B1") + self.techs("B2")

    def burn(self):
        return self.sol * SALARY["sol"] + self.all_techs() * SALARY["tech"] + self.upkeep

    def can_afford(self, amount, weeks=None):
        """Spending rule.  Until the first Monday: keep the floor.  Afterwards a purchase must leave the
        floor plus `weeks` Mondays of pay and upkeep, counting no income at all (a funding cut is only
        announced on the Monday it happens).  weeks=0: lethal kit for a standing garrison or squad;
        weeks=1 (burn_weeks): the income path (garrisons, squad A, base 2, the 2x2 labs, their staff);
        default: everything else, with the sortie reserve on top."""
        if not self.p["enforce_gate"]:
            return True
        need_cash = self.p["floor"]
        if weeks != 0 and self.day >= 7:
            w = self.p["burn_weeks"] if weeks == 1 else self.p["burn_weeks_other"]
            need_cash += w * self.burn() + (0 if weeks == 1 else self.p["ops_reserve"])
        return self.cash - amount >= need_cash

    def lethal(self):
        return self.guns + (self.heavy if self.p["launchers_count"] else 0)

    def supply(self, item):
        first, mean, low, _ = MARKET[item]
        weeks = self.week() - first + 1
        if weeks <= 0:
            return 0
        per = low if self.p["market"] == "min" else mean
        return int(per * weeks + 1e-9) - self.bought[item]

    def ammo_supply(self, kind):
        """Clips of one kind the market has offered so far and the plan has not bought."""
        total = 0
        for first, mean, low in AMMO[kind]:
            weeks = self.week() - first + 1
            if weeks > 0:
                total += (low if self.p["market"] == "min" else mean) * weeks
        return int(total + 1e-9) - self.clips_bought[kind]

    def take_clips(self, kind, n):
        """Add n clips from the market to the stores; returns how many the market had."""
        n = max(0, min(n, self.ammo_supply(kind)))
        self.clips_bought[kind] += n
        self.clips[kind] += n
        return n

    def spend_clips(self, shooters, why):
        """One battle: AP clips and plasma pods first (stores, then market), then HE and IN clips."""
        want = int(math.ceil(shooters * self.p["clips_per_sortie"]))
        for kind in ("ap", "other"):
            if self.clips[kind] < want:
                self.take_clips(kind, want - self.clips[kind])
            used = min(want, self.clips[kind])
            self.clips[kind] -= used
            self.clips_used[kind] += used
            want -= used
            if kind == "ap" and want and not any(l[1].startswith("AP clips") for l in self.log):
                self.log.append(("delay", "AP clips and plasma pods short; HE and IN clips used", self.day))
        if want:
            self.breaks.append((self.day, "ammunition short", "%d clips missing (%s)" % (want, why)))

    def build(self, kind, base, tag="cap_facilities"):
        cost, days, _ = FAC[kind]
        self.pay(cost, tag)
        self.builds.append((self.day + days, kind, base))

    # ------------------------------------------------------------ garrison arithmetic
    def planned_b2_techs(self):
        """Technicians base 2 will hold once every large lab ordered so far is staffed."""
        t = self.techs("B2")
        for kind in ("AQPL", "AW", "ABL"):
            if kind + "_ordered" in self.flags and kind + "_staffed" not in self.flags:
                t += max(0, (self.p["hull_engineers"] if kind == "AW" else 10) - self.hired_for(kind))
        return min(30, max(t, 10 if self.b2 else 0))

    def hired_for(self, kind):
        """Technicians at base 2 already hired or moved for this 2x2 facility (they are in techs("B2") too)."""
        seated = sum(x["staff"] for x in self.labs + self.shop if x["id"] == kind)
        return max(seated, self.pre.get(kind, 0))

    def targets(self, plan=False):
        p, d = self.p, self.day
        g = p["garrison"](d)
        n1 = need(g, self.techs("B1"), p)
        n2 = need(g, self.planned_b2_techs() if plan else self.techs("B2"), p) if self.b2 else 0
        a = p["squad_a"](d)
        b = p["squad_b"] if (p["second_squad"] and d >= p["squad_b_from"]) else 0
        return n1, n2, a, b

    def split(self):
        """Allocate soldiers in priority order: B1 garrison, squad A, B2 garrison, squad B, spares."""
        n1, n2, a, b = self.targets(plan=True)
        left = self.sol
        out = []
        for want in (n1, a, n2, b):
            got = min(left, want)
            out.append(got)
            left -= got
        return out + [left]

    def lethal_split(self):
        """Guns (Auto Cannon, Plasma Gun) go to the squads first; launchers arm garrisons only."""
        g1, a, g2, b, _ = self.split()
        guns, heavy = self.guns, (self.heavy if self.p["launchers_count"] else 0)
        la = min(a, guns); guns -= la
        l1 = min(g1, guns + heavy)
        heavy, guns = max(0, heavy - l1), guns - max(0, l1 - heavy)
        l2 = min(g2, guns + heavy)
        guns -= max(0, l2 - heavy)
        lb = min(b, guns)
        return dict(a=la, b=lb, g1=l1, g2=l2)

    def check_garrisons(self, why="daily"):
        n1, n2, a, b = self.targets()
        g1, sa, g2, sb, _ = self.split()
        ls = self.lethal_split()
        hard = self.day >= self.p["garrison_lethal_from"]
        for base, have, want, leth in (("B1", g1, n1, ls["g1"]), ("B2", g2, n2, ls["g2"])):
            if want and have < want:
                self.breaks.append((self.day, "garrison short at %s" % base, "%d of %d present (%s)" % (have, want, why)))
            elif want and leth < want:
                kind = "garrison lethal kit short at %s" % base
                if hard:
                    self.breaks.append((self.day, kind, "%d lethal of %d present (%s)" % (leth, want, why)))
                else:
                    self.soft.append((self.day, base, leth, want, why))

    # ------------------------------------------------------------ daily policy
    def midnight(self):
        d = self.day
        for b in [b for b in self.builds if b[0] <= d]:
            self.builds.remove(b)
            _, kind, base = b
            self.upkeep += FAC[kind][2]
            if kind == "LQ":
                self.beds[base] += 10
                if base == "B2":
                    self.b2_home = True
            elif kind == "QLAB":
                self.labs.append(dict(id="Q%d" % (len([l for l in self.labs if l["cls"] == "phys"]) + 1), cls="phys",
                                      base=base, seats=5, staff=0, large=False, topic=None, free=0))
            elif kind == "AQPL":
                self.labs.append(dict(id="AQPL", cls="phys", base=base, seats=10, staff=self.pre.pop("AQPL", 0), large=True, topic=None, free=0))
                self.mile("Advanced Quantum Lab built", "8th midnight after the order")
            elif kind == "ABL":
                self.labs.append(dict(id="ABL", cls="bio", base=base, seats=10, staff=self.pre.pop("ABL", 0), large=True, topic=None, free=0))
                self.mile("Advanced Biochemistry Lab built", "8th midnight after the order")
            elif kind == "AW":
                self.shop.append(dict(id="AW", base=base, seats=10, staff=self.pre.pop("AW", 0), large=True, job=None, prog=0, free=0))
                self.mile("Advanced Workshop built", "9th midnight after the order")
        for k in self.pool:
            arr = HIRE_ARRIVALS["sol" if k == "sol" else "tech"] * self.p["hire_luck"]
            self.pool[k] = self.pool[k] * (1 - HIRE_GONE) + arr
        if d % 7 == 0:
            self.monday()

    def monday(self):
        p, d = self.p, self.day
        funded = p["cut_day"] is None or d < p["cut_day"]
        if funded:
            self.earn(p["funding"], "in_funding")
        elif d == p["cut_day"]:
            self.mile("Funding cut", "input of variant c")
            p.update(p["on_cut"])                         # the cut ladder: levers change from this Monday
        self.pay(self.sol * SALARY["sol"] + self.all_techs() * SALARY["tech"], "pay_salaries")
        self.pay(self.upkeep, "pay_upkeep")
        self.air_owed += int(p["air_week"](self.week() - 1) * p["air_scale"])
        self.pay_air()
        if self.air_owed and not any(l[1].startswith("air budget") for l in self.log):
            self.log.append(("delay", "air budget deferred (%d unpaid)" % self.air_owed, d))
        self.pending_row = True

    def reserve(self):
        """Cash held back for critical-path orders that are due now (base 2, the 2x2 labs)."""
        r = sum(FAC[k][0] for k in self.pending if k != "ABL")
        if not self.b2 and (self.pending or self.large_soon()):
            r += B2_PRICE + 2 * FAC["SS"][0] + 3 * FAC["LQ"][0] + FAC["STORES"][0]
        return r

    def pay_air(self):
        """The air budget is paid after the floor, the next Monday's pay and the critical-path reserve.
        What cannot be paid is owed, not dropped: it is the first thing the schedule gives up."""
        if not self.air_owed:
            return
        keep = self.p["floor"] + self.reserve() + (self.p["burn_weeks"] * self.burn() if self.day % 7 or self.p["air_strict"] else 0)
        room = self.air_owed if not self.p["enforce_gate"] else int(max(0, min(self.air_owed, self.cash - keep)))
        if room:
            self.pay(room, "pay_air")
            self.air_owed -= room
        self.air_owed_max = max(self.air_owed_max, self.air_owed)

    def free_beds(self, base):
        g1, a, g2, b, sp = self.split()
        if base == "B1":
            used = self.techs("B1") + g1 + a + b + sp + (0 if self.b2_home else g2)
        else:
            used = self.techs("B2") + (g2 if self.b2_home else 0)
        return self.beds[base] - used

    def note_delay(self, what):
        if not any(l[1] == what for l in self.log):
            self.log.append(("delay", what, self.day))

    def hire(self, cls, n, base, weeks=None):
        key = "sol" if cls == "sol" else cls
        n = min(n, int(self.pool[key]))
        if n > 0 and self.free_beds(base) <= 0:
            self.note_delay("hire %s: no bed" % cls)
        n = min(n, self.free_beds(base))
        got = 0
        for _ in range(max(0, n)):
            fee = SALARY["sol" if cls == "sol" else "tech"]
            armour = None
            if cls == "sol":
                armour = next((a for a in ("armour_set", "marsec_set") if self.supply(a) > 0), None)
                if armour is None:
                    self.note_delay("hire soldier: no armour in the market")
                    break
            cost = fee + (RECRUIT_KIT + MARKET[armour][3] if armour else 0)
            if not self.can_afford(cost + fee, weeks):       # the fee now and the first Monday's pay
                self.note_delay("hire %s: cash" % ("soldier" if cls == "sol" else cls))
                break
            self.pay(fee, "cap_fees")
            if cls == "sol":
                self.pay(cost - fee, "cap_kit")
                self.bought[armour] += 1
                self.sol += 1
            else:
                self.tech[base][cls] += 1
            self.pool[key] -= 1
            got += 1
        return got

    def buy_lethal(self, safety, total):
        """Buy lethal primaries: `safety` kits (garrisons, squad A) down to the floor, the rest by the normal gate."""
        for item in GUNS + LAUNCHERS:
            if item in LAUNCHERS and not self.p["launchers_count"]:
                continue
            while self.lethal() < min(self.sol, total) and self.supply(item) > 0:
                price = MARKET[item][3]
                if not self.can_afford(price, 0 if self.lethal() < safety else None):
                    self.note_delay("lethal kit: cash")
                    return
                self.pay(price, "cap_kit")
                self.bought[item] += 1
                if item in GUNS:
                    self.guns += 1
                    self.take_clips("ap", CLIPS_WITH_GUN)
                else:
                    self.heavy += 1
        if self.lethal() < min(self.sol, total) and self.day >= self.p["garrison_lethal_from"]:
            self.note_delay("lethal kit: market stock")

    def policy(self):
        p, d = self.p, self.day
        if d == 1:
            self.earn(DAY1_SALES + p["bikes_day1"] * SPARE_CANNON, "in_sales")
            self.upkeep -= PSI_GYM_UPKEEP
            self.build("SS", "B1"); self.build("SS", "B1")
            self.build("LQ", "B1"); self.build("LQ", "B1")
            self.pay(p["bikes_day1"] * (BIKE + ARRAY) + p["missiles_day1"] * JANITOR, "pay_air")
            self.mile("Day-1 purchases committed", "the list of section 3; nothing else before the first Monday breaks the floor")
        # A third Living Quarters at B1: with the Day-1 four that is five new 1x1 rooms; the smallest start sites
        # (22 cells) have six free once the Psi-Gym is gone.  The two extra Quantum labs make seven: that arm
        # does not fit Warehouse Two or Warehouse Eleven.
        if p["qlabs"] and d >= p["qlabs_day"] and "qlabs" not in self.flags:
            if self.can_afford(2 * FAC["QLAB"][0], 1):
                self.build("QLAB", "B1"); self.build("QLAB", "B1")
                self.flags.add("qlabs")
                self.mile("Two extra Quantum labs ordered", "comparison arm only")
            else:
                self.note_delay("extra Quantum labs: cash")
        if d >= 5 and "lq3" not in self.flags and self.can_afford(FAC["LQ"][0], 1):
            self.build("LQ", "B1")
            self.flags.add("lq3")
        # soldiers: garrisons and squad A first (income path); lethal primaries follow
        n1, n2, a, b = self.targets(plan=True)
        g = p["garrison"](d)
        if "E1" in self.flags and not self.b2:
            n2 = need(g, 10, p)                            # the base-2 garrison is hired before the purchase
        core = 14 if d == 1 else n1 + a + n2 + (p["spares"] if d >= 14 else 0)
        if self.sol < core:
            self.hire("sol", core - self.sol, "B1", 1)
        self.buy_lethal(core, core)
        core -= p["spares"] if d >= 14 else 0
        blocked = False
        # staff the extra Quantum labs once the first manned recovery is won
        if "E1" in self.flags and "AQPL_staffed" not in self.flags:
            for lab in self.labs:
                if lab["cls"] == "phys" and lab["base"] == "B1" and lab["staff"] < lab["seats"]:
                    lab["staff"] += self.hire("phys", lab["seats"] - lab["staff"], "B1", 1)
        # second base: bought when the first 2x2 facility is two days from needing it and its garrison exists
        if not self.b2 and self.large_soon():
            pack = B2_PRICE + 2 * FAC["SS"][0] + 3 * FAC["LQ"][0] + FAC["STORES"][0]
            g2 = need(g, 10, p)
            if self.sol - n1 - a < g2:
                self.note_delay("base 2: garrison not hired")
            elif d >= p["garrison_lethal_from"] and self.lethal() < n1 + a + g2:
                self.note_delay("base 2: garrison has no lethal kit")
            elif not self.can_afford(pack, 1):
                self.note_delay("base 2: cash")
                blocked = True
            else:
                self.pay(B2_PRICE, "cap_facilities")
                self.b2 = d
                self.upkeep += LIFT_UPKEEP
                for kind in ("SS", "SS", "LQ", "LQ", "LQ", "STORES"):
                    self.build(kind, "B2")
                self.mile("Base 2 bought and garrisoned", "a 2x2 topic within 48 h, garrison of 10 with lethal kit staged, spending rule")
        blocked = self.place_large() or blocked
        self.staff_large()
        # squad B only when no critical-path order is waiting for cash
        want = core + b
        if d > 1 and not blocked and self.sol >= core:
            if self.sol < want:
                self.hire("sol", want - self.sol, "B1")
            self.buy_lethal(core, core + b)
        self.pay_air()
        self.sorties()
        self.check_garrisons()
        if d == 1:
            self.day1 = dict(self.flow, cash=self.cash)

    def large_soon(self):
        """True when a topic that unlocks a 2x2 facility is done or within 48 lab-hours of done."""
        for name in ("AW_T", "AQPL_T"):
            left = TOPICS[name][1] - self.prog[name]
            if name in self.done or (self.prog[name] > 0 and left <= 48 * SEATS["small"] * SKILL):
                return True
        return False

    def place_large(self):
        """Order researched 2x2 facilities at base 2 in critical-path order; the ABL only after the other two.
        The two last Living Quarters of base 2 are ordered with the facility named by `quarters_with`."""
        p = self.p
        for kind in ("AW", "AQPL", "ABL"):
            if kind not in self.pending or not self.b2:
                continue
            if kind == "ABL" and not ("AQPL_ordered" in self.flags and "AW_ordered" in self.flags):
                continue
            beds = 2 if kind == p["quarters_with"] else 0
            cost = FAC[kind][0] + beds * FAC["LQ"][0]
            if not self.can_afford(cost, 1):
                self.note_delay("%s order: cash" % kind)
                return True
            self.build(kind, "B2")
            for _ in range(beds):
                self.build("LQ", "B2")
            self.pending.remove(kind)
            self.flags.add(kind + "_ordered")
            self.mile({"AQPL": "Advanced Quantum Lab ordered", "AW": "Advanced Workshop ordered",
                       "ABL": "Advanced Biochemistry Lab ordered"}[kind], "topic done, 2x2 free at base 2, spending rule")
        return False

    def b2_room(self, n):
        """How many of n new technicians base 2's present garrison can absorb."""
        have = self.split()[2]
        while n > 0 and need(self.p["garrison"](self.day), self.techs("B2") + n, self.p) > have:
            n -= 1
        return n

    def prehire(self):
        """Hire the staff of a 2x2 facility during its last three build days so the seats fill on completion."""
        for ready, kind, base in self.builds:
            if kind not in ("AQPL", "AW", "ABL") or ready - self.day > 3:
                continue
            cls = {"AQPL": "phys", "AW": "eng", "ABL": "bio"}[kind]
            seats = 10 if kind != "AW" else self.p["hull_engineers"] - self.shop[0]["staff"]
            if kind == "AQPL":
                seats -= sum(l["staff"] for l in self.labs if l["cls"] == "phys" and l["id"] not in ("Q1", "AQPL"))
            want = seats - self.pre.get(kind, 0)
            n = self.b2_room(max(0, want))
            if n < want:
                self.note_delay("%s staff: base 2 garrison" % kind)
            self.pre[kind] = self.pre.get(kind, 0) + self.hire(cls, n, "B2", 1)

    def staff_large(self):
        p = self.p
        self.prehire()
        for lab in self.labs:
            if lab["id"] == "AQPL" and "AQPL_staffed" not in self.flags:
                # comparison arm: the physicists of the extra labs move to base 2 (one day in transit)
                src = [l for l in self.labs if l["cls"] == "phys" and l["base"] == "B1" and l["id"] != "Q1"]
                moved = sum(l["staff"] for l in src)
                if moved:
                    if self.b2_room(moved) < moved or self.free_beds("B2") < moved:
                        self.note_delay("AQPL staff: base 2 garrison or beds")
                        continue
                    for l in src:
                        l["staff"] = 0
                    self.tech["B1"]["phys"] -= moved
                    self.tech["B2"]["phys"] += moved
                    lab["staff"] += moved
                    lab["free"] = self.t + 24
                if lab["staff"] < 10:
                    lab["staff"] += self.hire("phys", self.b2_room(10 - lab["staff"]), "B2", 1)
                if lab["staff"] >= 10:
                    self.flags.add("AQPL_staffed")
            if lab["id"] == "ABL" and lab["staff"] < 10:
                n = self.b2_room(10 - lab["staff"])
                if n < 10 - lab["staff"]:
                    self.note_delay("ABL staff: base 2 garrison")
                lab["staff"] += self.hire("bio", n, "B2", 1)
                if lab["staff"] >= 10 and "ABL_staffed" not in self.flags:
                    self.flags.add("ABL_staffed")
                    for small in self.labs:               # a chain topic moves to the large lab; progress is kept
                        if small["cls"] == "bio" and small["topic"] and small["topic"].startswith("BLDG"):
                            small["topic"] = None
        for ws in self.shop:
            if ws["id"] != "AW" or "AW_staffed" in self.flags:
                continue
            if "AW_moved" not in self.flags:
                n = self.shop[0]["staff"]
                if self.b2_room(n) < n or self.free_beds("B2") < n:
                    self.note_delay("AW staff: base 2 garrison or beds")
                    continue
                self.shop[0]["staff"] = 0
                self.tech["B1"]["eng"] -= n
                self.tech["B2"]["eng"] += n
                ws["staff"] += n                              # one day in transit, charged to the whole shop
                ws["free"] = self.t + 24
                self.flags.add("AW_moved")
            n = self.b2_room(p["hull_engineers"] - ws["staff"])
            if n < p["hull_engineers"] - ws["staff"]:
                self.note_delay("AW staff: base 2 garrison")
            ws["staff"] += self.hire("eng", n, "B2", 1)
            if ws["staff"] >= p["hull_engineers"]:
                self.flags.add("AW_staffed")

    # ------------------------------------------------------------ sorties
    def casualties(self, x):
        self.kia_frac += x
        while self.kia_frac >= 1:
            self.kia_frac -= 1
            self.sol -= 1                     # the weapon comes home from a won battle; the armour does not
            self.flow["kia"] = self.flow.get("kia", 0) + 1
            self.kia_total += 1

    def sorties(self):
        p, d = self.p, self.day
        ls = self.lethal_split()
        g1, sa, g2, sb, _ = self.split()
        for flag, day, name in (("E1", p["e1_day"], "E1 first manned UFO recovery won"),
                                ("E3", p["e3_day"], "E3 Transporter recovery won")):
            if flag not in self.flags and d >= day and d not in self.busy_day:
                if sa >= 10 and ls["a"] >= 10:
                    self.busy_day.add(d)
                    self.check_garrisons(why=flag)
                    self.flags.add(flag)
                    self.spend_clips(10, flag)
                    self.pay(p["raid_overhead"], "cap_kit")
                    self.casualties(p["kia_recovery"])
                    self.mile(name, "squad A, 10 with lethal kit, on the Valkyrie; date is an input")
                else:
                    self.note_delay("%s: squad or lethal kit" % flag)
        if "SPEC" not in self.flags and d >= p["spec_day"] and "MODULE" in self.done:
            self.flags.add("SPEC")
            self.mile("First alien body in the Biochemistry lab", "date is an input; needs a Bio-Transport Module on the craft")
        # alien-building raids
        for k in range(10):
            if "BLDG%d" % k in self.done and "RAID%d" % k not in self.flags:
                ready = self.alien_ready.setdefault(k, self.done["BLDG%d" % k] + p["prep_hours"])
                if self.t + 23 >= ready and d not in self.busy_day:
                    if sa + sb >= p["alien_squad"] and ls["a"] + ls["b"] >= p["alien_squad"]:
                        self.busy_day.add(d)
                        self.check_garrisons(why="alien raid")
                        self.flags.add("RAID%d" % k)
                        self.done["RAID%d" % k] = max(self.t, ready) + p["raid_hours"]
                        self.spend_clips(p["alien_squad"], "alien raid")
                        self.casualties(p["kia_alien"])
                        self.pay(5000 + BREAKERS[k] + (BREAKER_LAUNCHERS if k == 0 else 0), "cap_kit")
                        self.mile("Raid %d won: %s" % (k + 1, CHAIN[k]),
                                  "its topic done + %d h preparation; squads A+B (%d) on the Bio-Transport" % (p["prep_hours"], p["alien_squad"]))
                        if k == 9:
                            self.mile("VICTORY", "tenth building destroyed")
                    else:
                        self.note_delay("alien raid %d: squads or lethal kit" % (k + 1))
                break
        # alert sweeps (land, make contact, leave): squad A on the Valkyrie, Wednesday and Saturday;
        # a sweep that finds the day booked flies on the next free day
        if d >= p["sweeps_from_day"] and d % 7 in {1: (2,), 2: (2, 5), 3: (0, 2, 5)}.get(p["sweeps_per_week"], ()):
            self.sweeps_due += 1
        if self.sweeps_due:
            if d not in self.busy_day and sa >= 6:
                self.busy_day.add(d)
                self.check_garrisons(why="sweep")
                self.sweeps_due -= 1
                self.sweeps_flown += 1
                self.spend_clips(min(sa, ls["a"]), "sweep")
                self.pay(p["sweep_overhead"], "cap_kit")
                self.casualties(p["kia_sweep"])
                self.flow["sweeps"] = self.flow.get("sweeps", 0) + 1
            else:
                self.sweeps_late += 1
                self.note_delay("sweep: day booked or squad A short")
        # Cult raids on fixed weekdays (Tuesday and Friday; plus Sunday under the cash carve-out)
        slots = {2: (1, 4), 3: (1, 4, 6)}[p["raids_per_week"]]
        open_window = (p["cult_until_day"] is None or d <= p["cult_until_day"]) and (
            p["cult_max"] is None or self.cult_total < p["cult_max"])
        if d >= p["cult_from_day"] and d % 7 in slots and d not in self.busy_day and open_window:
            squad, leth = (sb, ls["b"]) if (sb >= 8 and ls["b"] >= 8) else (sa, ls["a"])
            if squad >= 8 and leth >= 8:
                self.busy_day.add(d)
                self.check_garrisons(why="Cult raid")
                self.earn(p["loot_gross"], "in_cult")
                self.spend_clips(8, "Cult raid")
                self.pay(p["raid_overhead"], "cap_kit")
                self.casualties(p["kia_cult"])
                self.flow["cult_raids"] = self.flow.get("cult_raids", 0) + 1
                self.cult_total += 1
                self.mile("First Cult raid", "8 raiders with guns on the Wolfhound, every garrison intact, Day %d or later" % p["cult_from_day"])
            else:
                self.note_delay("Cult raid: squad or guns")

    # ------------------------------------------------------------ hourly work
    def startable(self, name):
        cls, hours, large, deps = TOPICS[name]
        if name in self.done or any(l["topic"] == name for l in self.labs):
            return False
        for dep in deps:
            if dep == "ANY_SYSTEM":
                if not any(x in self.done for x in ("PROP", "ENERGY", "CONTROL")):
                    return False
            elif dep in TOPICS or dep.startswith("RAID"):
                if dep not in self.done or self.done[dep] > self.t:
                    return False
            elif dep not in self.flags:
                return False
        return True

    def hour(self):
        p = self.p
        for lab in sorted(self.labs, key=lambda l: -l["staff"]):
            if lab["topic"] is None and lab["staff"] > 0 and self.t >= lab["free"]:
                for name in PRIORITY[lab["cls"]]:
                    if self.startable(name) and (lab["large"] or not TOPICS[name][2]):
                        if name.startswith("BLDG") and not self.best_bio(lab):
                            continue
                        lab["topic"] = name
                        break
            if lab["topic"] and self.t >= lab["free"]:
                name = lab["topic"]
                self.prog[name] += lab["staff"] * SKILL
                if self.prog[name] >= TOPICS[name][1]:
                    self.done[name] = self.t + 1
                    lab["topic"], lab["free"] = None, self.t + 1 + p["react"]
                    self.completed(name)
        for ws in self.shop:
            if ws["job"] is None and ws["staff"] > 0 and self.t >= ws["free"]:
                self.next_job(ws)
            if ws["job"] and self.t >= ws["free"]:
                ws["prog"] += ws["staff"] * SKILL
                hours = MODULE_MFG[0] if ws["job"] == "MOD" else HULL_MFG[0]
                if ws["prog"] >= hours:
                    job, ws["job"], ws["prog"] = ws["job"], None, 0
                    if job == "HULL1":
                        self.done["HULL1"] = self.t + 1
                        self.mile("First Bio-Transport hull built", "BIO-TRANSPORT researched, Advanced Workshop staffed")
                        self.pay(3 * PASSENGER_MODULE, "cap_kit")     # 4 + 12 seats; they displace stock modules
                        self.xing_at = ((self.t + 1 + 4) // 24 + 1) * 24      # first midnight with the craft across
                    elif job == "HULL":
                        self.earn(self.p["hull_price"], "in_hulls")
                        self.hulls_sold += 1
                        self.mile("First hull sold", "hull line running")
        if getattr(self, "xing_at", None) and self.t >= self.xing_at and "XING" not in self.flags:
            self.flags.add("XING")
            self.mile("First crossing: The Alien Dimension startable", "a craft is in the alien city at a day rollover")
        self.t += 1

    def best_bio(self, lab):
        """Chain topics go to the largest staffed Biochemistry lab."""
        top = max(l["staff"] for l in self.labs if l["cls"] == "bio")
        return lab["staff"] == top

    def next_job(self, ws):
        if not ws["large"]:
            if self.queue and "MODULE" in self.done:
                self.queue.pop(0)
                self.pay(MODULE_MFG[1], "cap_materials")
                ws["job"] = "MOD"
            return
        if "BIOTRANS" not in self.done:
            return
        if "HULL1" not in self.flags:
            if self.p["enforce_gate"] and self.cash - HULL_MFG[1] < self.p["floor"]:
                self.note_delay("first hull materials: cash")
                return
            self.flags.add("HULL1")
            self.pay(HULL_MFG[1], "cap_materials")
            ws["job"] = "HULL1"
        elif self.p["hull_line"] and "HULL1" in self.done:
            if self.cash >= HULL_MFG[1] or not self.p["enforce_gate"]:   # exempt from the floor: 34,000 back in two days
                self.pay(HULL_MFG[1], "cap_materials")
                ws["job"] = "HULL"

    def completed(self, name):
        if name == "AQPL_T":
            self.pending.append("AQPL")
            self.mile("Advanced Quantum Lab researched", "16,000 mh after any alien system topic")
            self.place_large()
        elif name == "AW_T":
            self.pending.append("AW")
            self.mile("Advanced Workshop researched", "24,000 mh after Dimension Probe")
            self.place_large()
        elif name == "ABL_T" and self.p["abl"]:
            self.pending.append("ABL")
            self.place_large()
        elif name == "BIOTRANS":
            self.mile("Bio-Transport researched", "Advanced Quantum Lab staffed; Dimension Probe and UFO type 3 done")
        elif name == "ALIEN_DIM":
            self.mile("The Alien Dimension researched", "6,000 mh after the crossing")
        if all(x in self.done for x in ("PROP", "ENERGY", "CONTROL")):
            self.mile("Three alien system topics done", "80,000 mh after E1 in the one Quantum lab")

    # ------------------------------------------------------------ run
    def row(self):
        g1, a, g2, b, sp = self.split()
        seats = {c: sum(l["seats"] for l in self.labs if l["cls"] == c) for c in ("phys", "bio")}
        seats["eng"] = sum(w["seats"] for w in self.shop)
        f = self.flow
        self.rows.append(dict(
            day=self.day, cash=self.cash, funding=-f.get("in_funding", 0), sales=-f.get("in_sales", 0),
            cult=-f.get("in_cult", 0), hulls=-f.get("in_hulls", 0),
            burn=f.get("pay_salaries", 0) + f.get("pay_upkeep", 0), air=f.get("pay_air", 0),
            capex=sum(v for k, v in f.items() if k.startswith("cap_")), raids=f.get("cult_raids", 0), kia=self.kia_total,
            owed=self.air_owed,
            sol=self.sol, lethal=self.lethal(), split="%d/%d/%d/%d/%d" % (g1, g2, a, b, sp),
            tech="%d/%d/%d" % tuple(self.tech["B1"][c] + self.tech["B2"][c] for c in ("phys", "bio", "eng")),
            bases=2 if self.b2 else 1, seats="%d/%d/%d" % (seats["phys"], seats["bio"], seats["eng"]),
            miles="; ".join(self.week_miles)))
        self.flow, self.week_miles = {}, []

    def run(self):
        p = self.p
        self.pending_row = False
        while self.day <= p["horizon"] and "VICTORY" not in [m[0] for m in self.miles]:
            if self.t % 24 == 0:
                self.midnight()
            if self.t % 24 == 0 or self.t == 12:
                self.policy()
                self.daily.append((self.day, self.cash, self.sol, self.lethal(), self.all_techs(), self.burn()))
                if self.pending_row:
                    self.row()
                    self.pending_row = False
            self.hour()
        if self.flow or self.week_miles:
            self.row()
        return self


def run(p):
    return Sim(deepcopy(p)).run()


# ------------------------------------------------------------------------- output
def md(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def k(x):
    return "{:,}".format(int(round(x)))


SHORT = {"Day-1 purchases committed": "Day-1 list", "First alien body in the Biochemistry lab": "first body",
         "E1 first manned UFO recovery won": "E1", "E3 Transporter recovery won": "E3", "First Cult raid": "Cult raid 1",
         "Three alien system topics done": "3 systems", "Base 2 bought and garrisoned": "base 2",
         "Advanced Workshop researched": "AW topic", "Advanced Workshop ordered": "AW ordered",
         "Advanced Quantum Lab researched": "AQPL topic", "Advanced Quantum Lab ordered": "AQPL ordered",
         "Advanced Biochemistry Lab ordered": "ABL ordered", "Advanced Workshop built": "AW built",
         "Advanced Quantum Lab built": "AQPL built", "Advanced Biochemistry Lab built": "ABL built",
         "Bio-Transport researched": "Bio-Transport topic", "First Bio-Transport hull built": "hull 1",
         "First crossing: The Alien Dimension startable": "crossing", "The Alien Dimension researched": "Alien Dimension topic",
         "First hull sold": "first hull sold", "Two extra Quantum labs ordered": "2 Quantum labs ordered"}


def short(name):
    if name.startswith("Raid "):
        return name.split(":")[0].replace(" won", "").lower()
    return SHORT.get(name, name)


def weekly(s, limit=20):
    """One row per Monday: money moved since the previous row, state after that Monday's funding and overheads."""
    rows = []
    for r in s.rows[:limit]:
        miles = "; ".join(short(m) for m in r["miles"].split("; ") if m)
        rows.append((r["day"], k(r["cash"]), k(r["funding"]), "%s (%d)" % (k(r["cult"]), r["raids"]), k(r["hulls"]),
                     k(r["burn"]), "%s (%s)" % (k(r["air"]), k(r["owed"])), k(r["capex"]), "%d (%d)" % (r["sol"], r["lethal"]),
                     r["split"], r["tech"], r["seats"], r["bases"], miles))
    return md(["Day", "Cash", "Funding", "Cult loot (raids)", "Hulls sold", "Pay + upkeep", "Air paid (owed)", "Capex + kit",
               "Soldiers (lethal kits)", "B1/B2/A/B/spare", "Technicians P/B/E", "Seats P/B/E", "Bases", "Milestones"], rows)


def milestone(s, name):
    for m in s.miles:
        if m[0] == name:
            return m[1]
    return None


KEY = ["First Cult raid", "E1 first manned UFO recovery won", "Base 2 bought and garrisoned", "Advanced Quantum Lab built",
       "Advanced Workshop built", "First Bio-Transport hull built", "First crossing: The Alien Dimension startable",
       "Raid 1 won: Sleeping Chamber", "Raid 6 won: Control Chamber", "VICTORY"]


def summary(s):
    first = s.breaks[0] if s.breaks else None
    delays = ", ".join("%s (Day %d)" % (l[1], l[2]) for l in s.log if l[0] == "delay") or "none"
    return first, delays


def report(key, p, title=None, limit=20):
    s = run(p)
    print("\n### Variant %s\n" % (title or p["name"]))
    print(weekly(s, limit))
    first, delays = summary(s)
    print("\nLowest cash: %s on Day %d.  Most air budget owed: %s.  Cult raids %d, sweeps %d (%d flown a day late), hulls sold %d, soldiers killed %d." % (
        k(s.min_cash[0]), s.min_cash[1], k(s.air_owed_max), s.cult_total, s.sweeps_flown, s.sweeps_late, s.hulls_sold, s.kia_total))
    print("Clips spent: %d AP clips and plasma pods, %d HE and IN clips; in stores at the end %d and %d; market stock not bought %d and %d." % (
        s.clips_used["ap"], s.clips_used["other"], s.clips["ap"], s.clips["other"], s.ammo_supply("ap"), s.ammo_supply("other")))
    print("First constraint broken: %s.  First day each gate held an action back: %s." % (
        "none" if not first else "Day %d, %s (%s)" % first, delays))
    if s.soft:
        worst = min(s.soft, key=lambda x: x[2] - x[3])
        print("Garrison lethal kit short before Day %d (accepted, section 8): Days %d-%d, worst Day %d at %s with %d lethal of %d present." % (
            s.p["garrison_lethal_from"], s.soft[0][0], s.soft[-1][0], worst[0], worst[1], worst[2], worst[3]))
    print("Key days: " + "; ".join("%s %s" % (n, milestone(s, n) or "not reached") for n in KEY))
    return s


def band():
    cases = [
        ("optimistic", dict(e1_day=8, e3_day=8, spec_day=4, loot_gross=45000, kia_cult=0.25, kia_recovery=0.5,
                            kia_alien=1.0, kia_sweep=0.1, hire_luck=1.3, prep_hours=24)),
        ("default", dict()),
        ("late", dict(e1_day=15, e3_day=22, spec_day=15, loot_gross=15000, kia_cult=1.0, kia_recovery=2.0,
                      kia_alien=2.5, kia_sweep=0.5, sweeps_per_week=3, clips_per_sortie=1.5, hire_luck=0.6,
                      market="min", prep_hours=105)),
    ]
    rows = []
    for vk in ("a", "b", "c"):
        for name, kw in cases:
            p = dict(VARIANTS[vk]); p.update(ADAPTED.get(vk, {})); p.update(kw)
            s = run(p)
            rows.append((vk, name) + tuple(milestone(s, n) or "-" for n in KEY) + (k(s.min_cash[0]), s.min_cash[1],
                        "none" if not s.breaks else "Day %d %s" % s.breaks[0][:2]))
    print(md(["Variant", "Case", "Cult raid 1", "E1", "Base 2", "AQPL built", "AW built", "Hull 1", "Crossing", "Raid 1",
              "Raid 6", "Victory", "Lowest cash", "on Day", "First break"], rows))
    print("\nInputs varied: " + "; ".join("%s: %s" % (n, ", ".join("%s=%s" % i for i in kw.items()) or "as BASE")
                                           for n, kw in cases))


def sensitivity():
    base = dict(VARIANTS["a"])
    cases = [("default", {}),
             ("two extra Quantum labs ordered Day 3", dict(qlabs=True)),
             ("no Advanced Biochemistry Lab", dict(abl=False)),
             ("launchers not counted as lethal kit", dict(launchers_count=False)),
             ("market at minimum stock every week", dict(market="min")),
             ("no staff dilution (roster rule of the engine today)", dict(dilution=False)),
             ("air budget halved", dict(air_scale=0.5)),
             ("base 2's last two quarters ordered with the workshop", dict(quarters_with="AW")),
             ("three Cult raids a week", dict(raids_per_week=3)),
             ("Cult raids from Day 8", dict(cult_from_day=8)),
             ("no Cult raids", dict(cult_from_day=999)),
             ("no hull line", dict(hull_line=False)),
             ("hulls sell at the 17,000 floor", dict(hull_price=HULL_PRICE // 2)),
             ("no sweeps", dict(sweeps_per_week=0)),
             ("three sweeps a week, 0.5 killed each", dict(sweeps_per_week=3, kia_sweep=0.5)),
             ("two clips a soldier a battle", dict(clips_per_sortie=2.0)),
             ("no Cult raids and no hull line", dict(cult_from_day=999, hull_line=False)),
             ("Cult window closes Day 35", dict(cult_until_day=35)),
             ("Cult raids stop at the tier-9 Monday, Day 49", dict(cult_until_day=48)),
             ("Cult raids stop after 16 (4,000 score at 250 each)", dict(cult_max=16)),
             ("loot 15,000 a raid", dict(loot_gross=15000)),
             ("preparation 0 h per building", dict(prep_hours=0)),
             ("preparation 105 h per building", dict(prep_hours=105)),
             ("spending rule off (buy on the planned day)", dict(enforce_gate=False))]
    rows = []
    for name, kw in cases:
        p = dict(base); p.update(kw)
        s = run(p)
        rows.append((name,) + tuple(milestone(s, n) or "-" for n in ("Base 2 bought and garrisoned", "First Bio-Transport hull built",
                    "Raid 1 won: Sleeping Chamber", "VICTORY")) + (max(r["sol"] for r in s.rows), s.kia_total, k(s.min_cash[0]), s.min_cash[1],
                    k(s.air_owed_max), s.clips_used["other"], "none" if not s.breaks else "Day %d %s" % s.breaks[0][:2]))
    print(md(["Change (variant a)", "Base 2", "Hull 1", "Raid 1", "Victory", "Most soldiers", "Killed", "Lowest cash", "on Day",
              "Most air budget owed", "HE and IN clips used", "First break"], rows))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--daily":
        p = dict(VARIANTS[sys.argv[2]]); p.update(ADAPTED.get(sys.argv[2], {}) if len(sys.argv) > 3 else {})
        s = run(p)
        print(md(["Day", "Cash", "Soldiers", "Lethal kits", "Technicians", "Weekly pay+upkeep"], s.daily))
        return
    print("## 1. Variants as designed (same policy, spending rule on; b and c cut to nine rows, they stall)")
    res = {}
    for key in ("a", "b", "c"):
        res[key] = report(key, VARIANTS[key], limit=20 if key == "a" else 9)
    print("\n### Day-1 ledger (variants a and c; b differs only in the opening balance)\n")
    d1 = res["a"].day1
    names = dict(in_sales="Sales: Stormdog, Airguard rounds, Elerium-115, displaced bike cannons", cap_facilities="2 Security Stations, 2 Living Quarters",
                 pay_air="Air arm: 4 Hoverbikes with Janitor arrays, 50 Janitor missiles",
                 cap_fees="Hire fees: %d soldiers (all the applicant pool holds; the rest of the 4 on Day 2)" % (d1["cap_fees"] // SALARY["sol"]),
                 cap_kit="Their armour, 2 AP grenades, medi-kit and sidearm each; 3 Auto Cannons with clips")
    rows = [("Opening balance", k(VARIANTS["a"]["opening"]))]
    rows += [(names[t], k(-d1[t])) for t in ("in_sales", "cap_facilities", "pay_air", "cap_fees", "cap_kit")]
    rows += [("Balance at the end of Day 1", k(d1["cash"]))]
    print(md(["Day 1", "Amount"], rows))
    print("\n## 2. Variants with purchases forced on the planned days (gates off): what breaks first\n")
    rows = []
    for key in ("a", "b", "c"):
        p = dict(VARIANTS[key]); p["enforce_gate"] = False
        s = run(p)
        cash = [b for b in s.breaks if b[1] == "cash below floor"]
        neg = next((d for d in s.daily if d[1] < 0), None)
        rows.append((key, "none" if not cash else "Day %d (%s)" % (cash[0][0], cash[0][2]),
                     "never" if not neg else "Day %d" % neg[0], k(s.min_cash[0]), s.min_cash[1], milestone(s, "VICTORY") or "-"))
    print(md(["Variant", "Cash first below the 20,000 floor", "Cash first below zero", "Lowest cash", "on Day", "Victory"], rows))
    print("\n## 3. Variants b and c after their cuts")
    for key in ("b", "c"):
        p = dict(VARIANTS[key]); p.update(ADAPTED[key])
        report(key, p, title=p["name"] + " - adapted: " + ", ".join("%s=%s" % i for i in ADAPTED[key].items()))
    print("\n## 4. Band (optimistic / default / late)\n")
    band()
    print("\n## 5. One-at-a-time changes\n")
    sensitivity()
    print("\n### Cult raids are what pays variants b and c (with their cuts; 300-day horizon)\n")
    rows = []
    for vk in ("b", "c"):
        for name, kw in (("default", {}), ("raids stop at the tier-9 Monday, Day 49", dict(cult_until_day=48)),
                         ("raids stop after 16 (4,000 score at 250 each)", dict(cult_max=16)),
                         ("loot 20,000 a raid", dict(loot_gross=20000)), ("loot 15,000 a raid", dict(loot_gross=15000))):
            p = dict(VARIANTS[vk]); p.update(ADAPTED[vk]); p.update(kw); p["horizon"] = 300
            s = run(p)
            rows.append((vk, name) + tuple(milestone(s, n) or "-" for n in ("Base 2 bought and garrisoned", "First Bio-Transport hull built",
                        "Raid 1 won: Sleeping Chamber", "VICTORY")) + (k(s.min_cash[0]), s.min_cash[1],
                        "none" if not s.breaks else "Day %d %s" % s.breaks[0][:2]))
    print(md(["Variant", "Change", "Base 2", "Hull 1", "Raid 1", "Victory", "Lowest cash", "on Day", "First break"], rows))
    print("\n## 6. Milestones (variant a, default inputs)\n")
    print(md(["Milestone", "Day", "Hour", "Condition"], [(m[0], m[1], "%02d:00" % m[2], m[3]) for m in res["a"].miles]))
    print("\n## 7. Supply checks\n")
    rows = []
    for d in (1, 7, 14, 21, 28, 35):
        w = (d - 7) // 7 + 2 if d >= 7 else 1
        def cum(item, per):
            first = MARKET[item][0]
            return int(MARKET[item][per] * max(0, w - first + 1) + 1e-9)
        g = START_LETHAL_GUNS + cum("auto_cannon", 1) + cum("plasma_gun", 1)
        h = cum("heavy_launcher", 1) + cum("minilauncher", 1)
        gm = START_LETHAL_GUNS + cum("auto_cannon", 2) + cum("plasma_gun", 2)
        hm = cum("heavy_launcher", 2) + cum("minilauncher", 2)
        rows.append((d, g, g + h, gm, gm + hm, 10 + cum("armour_set", 1), cum("marsec_set", 1)))
    print(md(["Day", "Guns owned if bought out (mean stock)", "Guns + launchers (mean)", "Guns (minimum stock)",
              "Guns + launchers (minimum)", "Megapol armour sets", "Marsec armour sets"], rows))
    print()
    print(md(["Other market rows the plan draws on", "Mean a week", "Minimum a week", "Price"],
             [(n, v[0], v[1], k(v[2])) for n, v in OTHER_SUPPLY.items()]))
    print()
    amm = lambda kind, col: " + ".join("%g" % r[col] for r in AMMO[kind])
    print(md(["Ammunition rows", "From week", "Mean a week", "Minimum a week"],
             [("Auto Cannon AP clip + Megapol Plasma Pod", "1, 2", amm("ap", 1), amm("ap", 2)),
              ("Auto Cannon HE clip + IN clip", "1, 1", amm("other", 1), amm("other", 2))]))
    print()
    print(md(["Technicians at the base", "Soldiers present to field 8", "to field 10", "to field 12"],
             [(t, need(8, t, BASE), need(10, t, BASE), need(12, t, BASE)) for t in (10, 15, 20, 25, 30, 45)]))


if __name__ == "__main__":
    main()
