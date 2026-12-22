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
    for b in ("clavicle", "upperarm", "forearm", "hand"):
        px, py, pz = clips.LIMBS[b][1]
        AVERAGE[f"{b}_{s}"] = Vector((px * x, py, pz))
CHEST = 2.25  # How far the average undersuit's chest lies before the shoulders.
BELLY = 2.2  # And its stomach before the hips.
TOE = clips.TOE  # Kept here, because shoes() replaces it.
STEPS = re.compile("walk|run|strafe")
ALOFT = re.compile("fly|jump|land")


def shoulder(at, out, side):
    """Where a solved pose carries a shoulder joint."""
    head, turn, last = at["hips"] + Vector(out["move"]), Matrix.Identity(3), "hips"
    for bone in ("hips", "spine", "chest", f"clavicle_{side}", f"upperarm_{side}"):
        head = head + turn @ (at[bone] - at[last])
        turn, last = turn @ (out[bone][0] if bone in out else Matrix.Identity(3)), bone
    return head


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
        names = "TOE", "HEEL", "SOLE", "KNEE", "PALM"
        keep = [getattr(clips, n) for n in names]
        for n, v in zip(names, (self.toe, self.heel, self.at["foot_l"].z, 2.15 * 0.95, keep[4] * self.fit.hand)):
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
        now = self.body.solve({**free, "move": out["move"]})
        for key, s in (("grip", "r"), ("palm_l", "l"), ("palm_r", "r")):
            if key not in pose:
                continue
            p, a, b = Vector(pose[key][:3]), shoulder(AVERAGE, was, s), shoulder(self.at, now, s)
            q = b + (p - a) * self.arms
            if key == "grip":
                q.y -= self.clear * (1 if pose.get("support") else 0.3)
            else:
                q.z += (p.z - q.z) * (1 - smoothstep(1.6, 4.0, p.z))  # A hand on the floor stays there.
            if key == "grip" and pose.get("support"):
                q += self.near(q, pose, now) * pose["support"]
            out[key] = (*q, *pose[key][3:])
        return out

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
