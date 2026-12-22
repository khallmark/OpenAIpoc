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
TOE = clips.TOE  # Kept here, because shoes() replaces it.
NEAR = 0.15  # A knee this close to where it rests is down.
STEPS = re.compile("walk|run|strafe")
ALOFT = re.compile("fly|jump|land")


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
        out = dict(pose)
        x, y, z = pose["move"]
        lying = smoothstep(40, 75, pose.get("hips", (0,))[0])
        out["move"] = (x, y, z * self.legs + self.deep * lying)
        for s in "lr":
            if f"ankle_{s}" not in pose or STEPS.search(name):
                continue
            ax, ay, az, *aim = pose[f"ankle_{s}"]
            if ALOFT.search(name) and not lying:
                was, now = AVERAGE["hips"] + Vector(pose["move"]), self.at["hips"] + Vector(out["move"])
                ax, ay, az = now + (Vector((ax, ay, az)) - was) * self.legs
            else:
                ay += (self.legs - 1) * (10.5 * lying + 5 * (1 - lying))
                # A foot on its toes stands as high as this boot is long.
                az += (self.toe - TOE) * math.sin(math.radians(aim[1])) * smoothstep(70, 110, aim[1])
            out[f"ankle_{s}"] = (ax, ay, az, *aim)
        free = {k: v for k, v in pose.items() if k not in ("grip", "support", "press_l", "press_r")}
        was = self.other.solve(free)
        self.kneel(out, free, was, lying)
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

    def kneel(self, out, free, was, lying):
        """Lower the hips until a knee that rests on the floor does so here
        too: the foot stays in place, so a longer leg would hold its knee up."""
        x, y, z = out["move"]
        free = {**free, **{k: out[k] for k in ("ankle_l", "ankle_r") if k in out}}
        for s in "lr":
            want = knee(self.other.at, was, s)
            rests = (1 - smoothstep(clips.KNEE + 0.1, clips.KNEE + 1.5, want)) * (1 - lying)
            if not rests:
                continue
            height = lambda drop: knee(self.at, self.body.solve({**free, "move": (x, y, z - drop)}), s)
            low, far = 0.0, 1.5
            want = max(want, height(far)) + NEAR  # A knee on the floor cannot go lower.
            if height(0) <= want:
                continue
            for _ in range(8):
                half = (low + far) / 2
                low, far = (half, far) if height(half) > want else (low, half)
            z -= far * rests
        out["move"] = (x, y, z)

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
