"""Solve the shared poses again for one body.

A pose is written for the average trooper. Feet stay where it puts them, so a
stride still covers the ground the game moves a person. Hips, hands and weapon
follow this body's legs, shoulders and arms."""

import math
import re
from contextlib import contextmanager

from mathutils import Matrix, Vector

import humanoid_clips as clips
from kit import smoothstep
from refit import ROOM

AVERAGE = {b: Vector(p) for b, p in (("hips", (0, 0.1, 13.5)), ("spine", (0, 0.1, 15.0)), ("chest", (0, 0.1, 17.2)))}
for s, x in (("l", 1), ("r", -1)):
    for b in ("clavicle", "upperarm", "forearm", "hand", "thigh", "shin", "foot"):
        px, py, pz = clips.LIMBS[b][1]
        AVERAGE[f"{b}_{s}"] = Vector((px * x, py, pz))
CHEST = 2.25  # How far the average undersuit's chest lies before the shoulders.
BELLY = 2.2  # And its stomach before the hips.
TOE, HEEL, SOLE = clips.TOE, clips.HEEL, clips.SOLE  # Kept here, because shoes() replaces them.
NEAR = 0.15  # A knee this close to where it rests is down.
STEPS = re.compile("walk|run|strafe")
ALOFT = re.compile("fly|jump|land")
KNEELS = [n for n in clips.CLIPS if re.fullmatch("(aim_)?kneel(_one_handed|_two_handed)?", n)]
GAIT = re.compile("walk|run")
# How men and women walk and run, as shares of the shared gait: the pelvis's
# tilt and turn, its way from side to side, the arms' swing, the width between
# the feet and how far they point out, then degrees that the chest leans over
# the standing leg. Measured differences are about two degrees; these are
# larger so that they show at the size the game draws people.
WALKS = {
    "female": {"tilt": 1.8, "turn": 1.45, "sway": 0.85, "swing": 1.15, "wide": 0.62, "out": 0.5, "lean": -0.6},
    "male": {"tilt": 0.65, "turn": 0.75, "sway": 1.35, "swing": 0.95, "wide": 1.2, "out": 1.6, "lean": 1.8},
}


def gait(pose, by):
    """The shared walk or run as a man or a woman does it. The feet keep their
    timing and stride, and the spine takes up what the pelvis adds."""
    out = dict(pose)
    x, y, z = pose["move"]
    (hx, tilt, turn), (sx, sy, sz), (cx, cy, cz) = pose["hips"], pose["spine"], pose["chest"]
    out["move"] = (x * by["sway"], y, z)
    out["hips"] = (hx, tilt * by["tilt"], turn * by["turn"])
    out["spine"] = (sx, sy + tilt * (1 - by["tilt"]), sz + turn * (1 - by["turn"]))
    out["chest"] = (cx, cy + by["lean"] * max(-1, min(1, -tilt / 2.2)), cz)
    for s in "lr":
        ax, ay, az, left, up = pose[f"ankle_{s}"]
        out[f"ankle_{s}"] = (ax * by["wide"], ay, az, left * by["out"], up)
        if f"upperarm_{s}" in pose:
            sw, *rest = pose[f"upperarm_{s}"]
            out[f"upperarm_{s}"] = (sw * by["swing"], *rest)
    return out


def shoulder(at, out, side):
    """Where a solved pose carries a shoulder joint."""
    head, turn, last = at["hips"] + Vector(out["move"]), Matrix.Identity(3), "hips"
    for bone in ("hips", "spine", "chest", f"clavicle_{side}", f"upperarm_{side}"):
        head = head + turn @ (at[bone] - at[last])
        turn, last = turn @ (out[bone][0] if bone in out else Matrix.Identity(3)), bone
    return head


def knee(at, out, side):
    """How high a solved pose carries a knee joint."""
    turn = out["hips"][0]
    head = at["hips"] + Vector(out["move"]) + turn @ (at[f"thigh_{side}"] - at["hips"])
    return (head + turn @ out[f"thigh_{side}"][0] @ (at[f"shin_{side}"] - at[f"thigh_{side}"])).z


class Moves:
    def __init__(self, arm, fit):
        self.fit = fit
        self.at = {b: Vector(v[1]) for b, v in fit.bones.items()}
        self.body = clips.Body(arm)
        self.other = clips.Body(arm)
        self.other.at = {**self.other.at, **AVERAGE}
        size = lambda at: sum((at[a] - at[b]).length for a, b in (("upperarm_r", "forearm_r"), ("forearm_r", "hand_r")))
        self.legs, self.arms = self.at["thigh_l"].z / 13.2, size(self.at) / size(AVERAGE)
        bust = fit.trunk(0.45, fit.marks["bust"]) - fit.trunk.centre(fit.marks["bust"])[1] + self.at["upperarm_l"].y
        self.clear = max(0.0, float(bust) - CHEST)
        self.heel = fit.foot["heel"] - self.at["foot_l"].y
        self.toe = fit.foot["length"] - self.heel
        # Lying down, a deeper body rests higher off the floor, and so does a
        # man's groin plate, which stands further out.
        front = [float(fit.trunk(0.0, z) - fit.trunk.centre(z)[1]) + self.at["hips"].y for z in (fit.marks["crotch"] + 1, fit.marks["waist"], fit.marks["bust"])]
        room = ROOM["groin"]
        self.deep = max(0.0, max(front) - BELLY) + room[fit.person["sex"]] - room["female"]
        # One value for every kneeling pose, so that the hips move evenly and clips meet.
        self.drop = 0.0
        with self.shoes():
            self.drop = max(self.kneel(clips.CLIPS[n][1](k / 4)) for n in KNEELS for k in range(4))

    @contextmanager
    def shoes(self):
        """This body's feet, knees and palms instead of the average's."""
        names = "TOE", "HEEL", "SOLE", "PALM"
        keep = [getattr(clips, n) for n in names]
        for n, v in zip(names, (self.toe, self.heel, self.at["foot_l"].z, keep[3] * self.fit.hand)):
            setattr(clips, n, v)
        try:
            yield
        finally:
            for n, v in zip(names, keep):
                setattr(clips, n, v)

    def adapt(self, name, pose):
        if GAIT.match(name):
            pose = gait(pose, WALKS[self.fit.person["sex"]])
        out = dict(pose)
        x, y, z = pose["move"]
        lying = smoothstep(40, 75, pose.get("hips", (0,))[0])
        low = smoothstep(1.5, 7.0, -z) * (1 - lying) if "kneel" in name else 0
        out["move"] = (x, y, z * self.legs + self.deep * lying - self.drop * low)
        for s in "lr":
            if f"ankle_{s}" not in pose or STEPS.search(name):
                continue
            ax, ay, az, *aim = pose[f"ankle_{s}"]
            aloft = ALOFT.search(name)
            if aloft and not lying:
                was, now = AVERAGE["hips"] + Vector(pose["move"]), self.at["hips"] + Vector(out["move"])
                ax, ay, az = now + (Vector((ax, ay, az)) - was) * self.legs
            else:
                stands = 0 if aloft else 1 - lying
                # Longer shins reach further back along the floor.
                ay += (self.legs - 1) * (10.5 * lying + 5 * (1 - lying) * (1 if aloft else smoothstep(85, 115, aim[1])))
                x_, y_, z_ = self.boot(s, *aim) * stands
                # Otherwise a foot on its toes only stands as high as this boot is long.
                z_ += (self.toe - TOE) * math.sin(math.radians(aim[1])) * smoothstep(70, 110, aim[1]) * (1 - stands)
                ax, ay, az = ax + x_, ay + y_, az + z_
            out[f"ankle_{s}"] = (ax, ay, az, *aim)
        free = {k: v for k, v in pose.items() if k not in ("grip", "support", "press_l", "press_r")}
        was = self.other.solve(free)
        if rests := max(pose.get("prop_l", 0), pose.get("prop_r", 0)):
            self.lower(out, free, was, rests)
        now = self.body.solve({**free, **{k: out[k] for k in ("move", "spine", "chest") if k in out}})
        for key, s in (("grip", "r"), ("palm_l", "l"), ("palm_r", "r")):
            if key not in pose:
                continue
            p, a, b = Vector(pose[key][:3]), shoulder(AVERAGE, was, s), shoulder(self.at, now, s)
            q = b + (p - a) * self.arms
            if key == "grip":
                q.y -= self.clear * (1 if pose.get("support") else 0.3) * (1 - lying)  # Lying down, the weapon is beside the chest.
                q.z += (p.z - q.z) * lying  # The elbows rest on the floor, not at the height of the shoulders.
            else:
                q.z += (p.z - q.z) * (1 - smoothstep(1.6, 4.0, p.z))  # A hand on the floor stays there.
            if key == "grip" and pose.get("support"):
                q += self.near(q, pose, now) * pose["support"]
            out[key] = (*q, *pose[key][3:])
        return out

    def boot(self, side, left, up):
        """How far this body's ankle is from the average one, in boots that
        touch the floor at the same place."""
        yaw = clips.turn(z=left if side == "l" else -left)
        pivot = Vector((0, TOE - self.toe if up > 0 else self.heel - HEEL, SOLE - self.at["foot_l"].z))
        return yaw @ (pivot - clips.turn(x=up) @ pivot) - Vector((0, 0, pivot.z))

    def kneel(self, pose):
        """How far to lower the hips until the knee that rests on the floor does
        so here too: the foot stays in place, so a longer leg would hold it up."""
        free = {k: v for k, v in pose.items() if k not in ("grip", "support")}
        x, y, z = pose["move"]
        height = lambda drop: knee(self.at, self.body.solve({**free, "move": (x, y, z * self.legs - drop)}), "l")
        low, far = 0.0, 1.5
        want = max(knee(self.other.at, self.other.solve(free), "l"), height(far)) + NEAR  # A knee on the floor cannot go lower.
        if height(0) <= want:
            return 0.0
        for _ in range(8):
            half = (low + far) / 2
            low, far = (half, far) if height(half) > want else (low, half)
        return far

    def lower(self, out, free, was, rests):
        """Arch the back less, until the elbows of these arms reach the floor."""
        upper = lambda at: (at["upperarm_l"] - at["forearm_l"]).length
        height = lambda at, solved: sum(shoulder(at, solved, s).z for s in "lr") / 2 - upper(at)
        spine, chest = (out.get(b, (0, 0, 0)) for b in ("spine", "chest"))
        bend, step, want = 0.0, 5.0, height(AVERAGE, was)
        for _ in range(4):
            tries = []
            for b in (bend, bend + step):
                out["spine"], out["chest"] = (spine[0] + b / 2, *spine[1:]), (chest[0] + b / 2, *chest[1:])
                tries.append(height(self.at, self.body.solve({**free, **{k: out[k] for k in ("move", "spine", "chest")}})))
            bend += step * (want - tries[0]) / (tries[1] - tries[0])
            step = 1.0
        bend *= rests
        out["spine"], out["chest"] = (spine[0] + bend / 2, *spine[1:]), (chest[0] + bend / 2, *chest[1:])

    def near(self, grip, pose, out):
        """How far to bring a weapon in, so that the left hand reaches it."""
        aim = clips.facing(*pose["grip"][3:])
        hand = aim @ clips.turn(x=-62) @ clips.turn(y=38)
        wrist = grip + aim @ clips.SUPPORT - hand @ Vector((-clips.PALM.x, clips.PALM.y, clips.PALM.z))
        way = shoulder(self.at, out, "l") - wrist
        arm = sum((self.at[a] - self.at[b]).length for a, b in (("upperarm_l", "forearm_l"), ("forearm_l", "hand_l")))
        return way.normalized() * max(0.0, way.length - 0.97 * arm)

    def solve(self, name, time):
        with self.shoes():
            return self.body.solve(self.adapt(name, clips.CLIPS[name][1](time)))
