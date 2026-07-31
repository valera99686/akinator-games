# -*- coding: utf-8 -*-
"""Неоновий 3D-джин для ursina — живий, із плавними виразними анімаціями.

Силует: тюрбан із самоцвітом, обличчя (зіниці/брови/рот), борідка, сережки,
складені руки, медальйон і димний хвіст-вихор.

Анімації:
  idle  — багаточастотний політ + бічний дрейф + дихання + хитання по 3 осях,
          моргання (інколи подвійне), «роззирання» очима, пульсація самоцвіта,
          легке похитування рук, обертання німба, хвіст-вихор, дим, що здіймається,
          випадкові спонтанні жести (флуриші);
  колір джина залежить від «гарячості» (бірюзовий → магента → гарячий помаранчевий),
  а коли дуже близько — швидший пульс ореолу й збуджене тремтіння;
  плавні вирази (брови/рот lerp-аються до цілі), зіниці розширюються/мружаться;
  жестикуляція рук на відповіді та здогаді;
  react / say / thinking / guessing (з замахом) / celebrate (подвійний оберт +
  феєрверк) / give_up / curious / intro.
"""

import math
import random
from ursina import (Entity, color, time, invoke, curve, lerp, destroy)

import art


def tex(pil_image):
    from ursina import Texture
    return Texture(pil_image)


MOOD = {
    "cyan": color.cyan, "green": color.lime, "red": color.red,
    "yellow": color.yellow, "magenta": color.magenta, "white": color.white,
}
CYAN, PURPLE, MAGENTA = color.cyan, color.violet, color.magenta

R_HALO, N_NODES, N_PARTICLES, N_EMBERS = 2.2, 12, 14, 6


def warm_color(c):
    """0 — холодний бірюзовий, 1 — гарячий помаранчевий (через магенту)."""
    if c < 0.5:
        return lerp(color.cyan, color.magenta, c * 2)
    return lerp(color.magenta, color.orange, (c - 0.5) * 2)


class Genie(Entity):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.t = 0.0
        self.base_y = self.y
        self.base_color = CYAN
        self.confidence_val = 0.0
        self.target_z = 0.0
        self.spin = 26.0
        self.spinning = False
        self.arm_busy = False
        self.eye_sy = 0.2
        self.pupil_scale_t = 0.5
        self.blink_t = random.uniform(2.0, 4.0)
        self.blink_phase = -1.0
        self.look_t = random.uniform(1.0, 3.0)
        self.look_target = (0.0, 0.0)
        self.talk_t = 0.0
        self.flourish_t = random.uniform(5.0, 9.0)
        self.brow_l_t, self.brow_r_t = 0.0, 0.0
        self.mouth_w_t, self.mouth_y_t = 0.5, -0.30
        self._build()
        self.thinking()

    # ----------------------------------------------------------- побудова
    def _build(self):
        glow_cyan = tex(art.glow("cyan", size=256))
        glow_mag = tex(art.glow("magenta", size=256))
        soft = tex(art.glow("cyan", size=128, power=1.7))
        ember_tex = tex(art.glow("cyan", size=64, power=1.5))

        self.aura = Entity(parent=self, model="quad", texture=glow_cyan,
                           scale=5.2, z=0.7, color=CYAN, billboard=True)

        # ----- голова + обличчя -----
        self.head = Entity(parent=self, model="sphere", color=color.azure, scale=1.5)
        Entity(parent=self.head, model="sphere", color=PURPLE,
               scale=(1.18, 0.62, 1.18), position=(0, 0.48, 0))
        Entity(parent=self.head, model="sphere", color=color.magenta,
               scale=(1.24, 0.16, 1.24), position=(0, 0.22, 0))
        Entity(parent=self.head, model="sphere", color=PURPLE,
               scale=(0.34, 0.5, 0.34), position=(0, 0.9, 0))
        self.gem = Entity(parent=self.head, model="diamond", color=color.cyan,
                          scale=(0.26, 0.34, 0.26), position=(0, 0.58, -0.5))
        self._gem_base = (0.26, 0.34, 0.26)
        Entity(parent=self.gem, model="quad", texture=soft, billboard=True,
               scale=2.6, color=color.cyan, z=0.05)

        self.eyes, self.pupils = [], []
        for sx in (-0.26, 0.26):
            eye = Entity(parent=self.head, model="sphere", color=color.white,
                         scale=0.2, position=(sx, 0.06, -0.44))
            Entity(parent=eye, model="quad", texture=soft, billboard=True,
                   scale=2.4, color=color.cyan, z=0.06)
            pupil = Entity(parent=eye, model="sphere", color=color.azure,
                           scale=0.5, position=(0, 0, -0.55))
            pupil.base_x, pupil.base_y = 0.0, 0.0
            self.eyes.append(eye)
            self.pupils.append(pupil)

        self.brows = []
        for sx in (-0.26, 0.26):
            self.brows.append(Entity(parent=self.head, model="cube", color=color.cyan,
                                     scale=(0.32, 0.06, 0.06), position=(sx, 0.28, -0.48)))

        self.mouth = Entity(parent=self.head, model="cube", color=color.cyan,
                            scale=(0.5, 0.08, 0.06), position=(0, -0.3, -0.48))
        Entity(parent=self.head, model="sphere", color=PURPLE,
               scale=(0.2, 0.34, 0.16), position=(0, -0.52, -0.42))
        for sx in (-0.78, 0.78):
            Entity(parent=self.head, model="diamond", color=color.magenta,
                   scale=(0.12, 0.18, 0.12), position=(sx, -0.18, 0))

        # ----- тулуб + руки + медальйон -----
        self.torso = Entity(parent=self, model="sphere", color=color.azure,
                            scale=(1.45, 0.8, 1.1), position=(0, -1.0, 0))
        self._torso_base = (1.45, 0.8, 1.1)
        Entity(parent=self.torso, model="diamond", color=color.magenta,
               scale=(0.2, 0.26, 0.2), position=(0, 0.1, -0.5))
        self.arms = []
        for rz, dy, dz in ((22, -0.92, -0.45), (-22, -0.98, -0.5)):
            arm = Entity(parent=self, model="sphere", color=CYAN,
                         scale=(0.95, 0.24, 0.24), position=(0, dy, dz), rotation_z=rz)
            arm.base_rz = rz
            Entity(parent=arm, model="sphere", color=color.azure, scale=(0.28, 1.0, 1.0),
                   position=(0.42 if rz > 0 else -0.42, 0, 0))
            self.arms.append(arm)

        # ----- хвіст-вихор -----
        self.tail = []
        for j, (sc, y) in enumerate([(0.9, -1.5), (0.72, -1.95), (0.56, -2.35)]):
            self.tail.append(Entity(parent=self, model="sphere",
                                    color=lerp(CYAN, MAGENTA, 0.3 + 0.25 * j),
                                    scale=sc, position=(0, y, 0.05)))
        for sc, y in [(1.0, -2.7), (0.8, -2.95), (0.6, -3.15), (0.42, -3.32)]:
            self.tail.append(Entity(parent=self, model="quad", texture=glow_mag,
                                    billboard=True, color=MAGENTA, scale=sc,
                                    position=(0, y, 0.1)))

        # ----- німб + частинки + дим -----
        self.halo = Entity(parent=self, rotation_x=72)
        for a in range(N_NODES):
            ang = a / N_NODES * math.tau
            Entity(parent=self.halo, model="sphere", color=MAGENTA, scale=0.13,
                   position=(math.cos(ang) * R_HALO, 0, math.sin(ang) * R_HALO))

        self.particles = []
        for i in range(N_PARTICLES):
            p = Entity(parent=self, model="quad", texture=ember_tex, billboard=True,
                       scale=0.42, color=CYAN)
            p.ang = i / N_PARTICLES * math.tau
            p.rad = 1.8 + (i % 3) * 0.25
            p.speed = 0.7 + (i % 4) * 0.18
            self.particles.append(p)

        self.embers = []
        for i in range(N_EMBERS):
            e = Entity(parent=self, model="quad", texture=ember_tex, billboard=True,
                       scale=0.3, color=color.cyan)
            e.ph = random.uniform(0, 1)
            e.side = random.choice((-1, 1))
            e.x0 = e.side * random.uniform(0.5, 0.9)
            e.spd = random.uniform(0.25, 0.5)
            self.embers.append(e)

    # ------------------------------------------------------- вирази (цілі)
    def _face(self, mood):
        if mood == "happy":
            self.brow_l_t, self.brow_r_t = -14, 14
            self.mouth_w_t, self.mouth_y_t = 0.74, -0.26
        elif mood == "angry":
            self.brow_l_t, self.brow_r_t = 22, -22
            self.mouth_w_t, self.mouth_y_t = 0.34, -0.32
        elif mood == "idk":
            self.brow_l_t, self.brow_r_t = 14, -4
            self.mouth_w_t, self.mouth_y_t = 0.32, -0.30
        elif mood == "sad":
            self.brow_l_t, self.brow_r_t = -18, 18
            self.mouth_w_t, self.mouth_y_t = 0.40, -0.40
        else:
            self.brow_l_t = self.brow_r_t = 0
            self.mouth_w_t, self.mouth_y_t = 0.5, -0.30

    def _flash(self, name):
        c = MOOD.get(name, CYAN)
        self.aura.color = c
        self.aura.animate_color(self.base_color, duration=0.7)
        for e in self.eyes:
            e.color = c
            e.animate_color(color.white, duration=0.7)

    def _set_pupils(self, val, reset_after=0.6):
        self.pupil_scale_t = val
        invoke(lambda: setattr(self, "pupil_scale_t", 0.5), delay=reset_after)

    def _arms(self, delta, hold=0.25):
        self.arm_busy = True
        for arm in self.arms:
            s = 1 if arm.base_rz > 0 else -1
            arm.animate("rotation_z", arm.base_rz + s * delta, duration=0.18,
                        curve=curve.out_back)
            invoke(lambda a=arm: a.animate("rotation_z", a.base_rz, duration=0.3),
                   delay=0.18 + hold)
        invoke(lambda: setattr(self, "arm_busy", False), delay=0.18 + hold + 0.3)

    def _nod(self, amt=1.0):
        ry, a = self.head.rotation_y, 18 * amt
        self.head.animate_rotation((a, ry, 0), duration=0.14, curve=curve.out_back)
        invoke(lambda: self.head.animate_rotation((0, ry, 0), duration=0.22), delay=0.16)
        self.head.animate("y", 0.12 * amt, duration=0.12, curve=curve.out_back)
        invoke(lambda: self.head.animate("y", 0.0, duration=0.18), delay=0.14)

    def _shake(self, amt=1.0):
        a = 22 * amt
        self.head.animate_rotation((0, a, 0), duration=0.08)
        invoke(lambda: self.head.animate_rotation((0, -a, 0), duration=0.12), delay=0.08)
        invoke(lambda: self.head.animate_rotation((0, 0, 0), duration=0.12), delay=0.22)

    def _tilt(self, amt=1.0):
        a = 18 * amt
        self.head.animate_rotation((0, 0, a), duration=0.15, curve=curve.out_back)
        invoke(lambda: self.head.animate_rotation((0, 0, 0), duration=0.2), delay=0.3)

    # --------------------------------------------------------- публічне API
    def react(self, kind):
        amt = 1.0 if kind in ("yes", "no") else 0.6
        if kind in ("yes", "prob_yes"):
            self._face("happy"); self._flash("green"); self._nod(amt)
            self._arms(16); self._set_pupils(0.6, 0.5)
        elif kind in ("no", "prob_no"):
            self._face("angry"); self._flash("red"); self._shake(amt)
            self._arms(-12); self._set_pupils(0.38, 0.5)
        else:
            self._face("idk"); self._flash("yellow"); self._tilt(1.0)
            self._arms(7); self._set_pupils(0.5, 0.3)

    def say(self):
        self.talk_t = 0.85

    def set_confidence(self, c):
        self.confidence_val = max(0.0, min(1.0, c))
        self.target_z = -self.confidence_val * 1.4
        self.spin = 26 + self.confidence_val * 70
        w = warm_color(self.confidence_val)
        self.base_color = w
        self.aura.animate_color(w, duration=0.5)
        for p in self.particles:
            p.color = w
        for e in self.embers:
            e.color = w
        self.head.color = lerp(color.azure, MAGENTA, self.confidence_val)
        self.gem.color = lerp(color.cyan, color.white, self.confidence_val)

    def thinking(self):
        self._face("neutral")
        self.look_target = (0.0, 0.03)

    def guessing(self):
        self._face("happy")
        self.spin = 150
        self._flash("magenta")
        self._arms(30, hold=0.6)
        self._set_pupils(0.74, 1.4)
        self.head.animate("z", 0.25, duration=0.15, curve=curve.out_cubic)
        invoke(lambda: self.head.animate("z", 0.0, duration=0.3, curve=curve.out_back),
               delay=0.18)
        self.head.animate_scale(1.16, duration=0.2, curve=curve.out_back)
        invoke(lambda: self.head.animate_scale(1.0, duration=0.25), delay=0.25)
        invoke(lambda: setattr(self, "spin", 26 + self.confidence_val * 70), delay=1.4)

    def celebrate(self):
        self._face("happy")
        self.spinning = True
        self.animate_rotation((0, self.rotation_y + 720, 0), duration=1.2,
                              curve=curve.out_cubic)
        invoke(lambda: setattr(self, "spinning", False), delay=1.25)
        self._flash("green")
        self._arms(36, hold=0.8)
        self._set_pupils(0.7, 1.6)
        self.confidence_val = 1.0
        self.spin = 220
        invoke(lambda: setattr(self, "spin", 40), delay=1.7)
        self.burst()

    def burst(self, n=28):
        cols = ["cyan", "magenta", "green", "yellow", "white"]
        spark_tex = tex(art.glow("white", size=64, power=1.5))
        for i in range(n):
            ang = i / n * math.tau + random.uniform(-0.12, 0.12)
            rad = random.uniform(2.2, 4.0)
            cname = random.choice(cols)
            spark = Entity(parent=self, model="quad", billboard=True,
                           texture=spark_tex, scale=random.uniform(0.4, 0.9),
                           color=MOOD.get(cname, CYAN), position=(0, 0.2, 0))
            spark.animate_position((math.cos(ang) * rad, math.sin(ang) * rad + 0.2,
                                    random.uniform(-0.4, 0.4)),
                                   duration=0.9, curve=curve.out_cubic)
            spark.animate_scale(0.05, duration=0.9)
            spark.animate_color(color.clear, duration=0.9)
            destroy(spark, delay=1.0)

    def give_up(self):
        self._face("sad")
        self.head.animate_rotation((-22, 0, 0), duration=0.5)
        self.target_z = 0.0
        self.aura.animate_color(color.gray, duration=0.6)
        self._set_pupils(0.42, 1.5)
        self.spin = 10

    def curious(self):
        self._face("idk")
        self._tilt(0.8)

    def intro(self):
        base = self.scale
        self.scale = base * 0.25
        self.animate_scale(base, duration=0.55, curve=curve.out_back)
        self.spin = 170
        invoke(lambda: setattr(self, "spin", 26 + self.confidence_val * 70), delay=1.1)

    def _flourish(self):
        """Випадковий спонтанний жест під час простою."""
        if self.spinning or self.arm_busy:
            return
        self.head.animate("y", 0.16, duration=0.16, curve=curve.out_back)
        invoke(lambda: self.head.animate("y", 0.0, duration=0.22), delay=0.2)
        self.brow_l_t, self.brow_r_t = -16, 16
        invoke(lambda: setattr(self, "brow_l_t", 0.0), delay=0.8)
        invoke(lambda: setattr(self, "brow_r_t", 0.0), delay=0.8)
        self._arms(12, hold=0.2)
        self.spin = max(self.spin, 130)
        invoke(lambda: setattr(self, "spin", 26 + self.confidence_val * 70), delay=1.0)

    # ---------------------------------------------------------- щокадрова
    def update(self):
        dt = time.dt
        self.t += dt
        t = self.t

        # органічний політ + бічний дрейф + дихання
        self.y = self.base_y + math.sin(t * 1.6) * 0.11 + math.sin(t * 0.83) * 0.05
        self.x = math.sin(t * 0.6) * 0.07
        br = 1.0 + math.sin(t * 1.6) * 0.05
        self.torso.scale_x = self._torso_base[0] * (2.0 - br)
        self.torso.scale_y = self._torso_base[1] * br
        if not self.spinning:
            self.rotation_y = math.sin(t * 0.5) * 6
            self.rotation_z = math.sin(t * 0.8) * 2.0
            self.rotation_x = math.sin(t * 0.65) * 1.5

        # збуджене тремтіння, коли дуже «гаряче»
        if self.confidence_val > 0.7:
            j = (self.confidence_val - 0.7) / 0.3 * 0.05
            self.x += math.sin(t * 42) * j
            self.y += math.cos(t * 37) * j * 0.6

        # ореол: пульс пришвидшується з упевненістю + нахил до гравця
        ps = 2.0 + self.confidence_val * 3.5
        self.aura.scale = (5.2 + math.sin(t * ps) * (0.25 + self.confidence_val * 0.18)
                           + self.confidence_val * 1.6)
        self.z = lerp(self.z, self.target_z, dt * 3)

        # самоцвіт пульсує
        gp = 1.0 + math.sin(t * 3.0) * 0.12
        self.gem.scale = (self._gem_base[0] * gp, self._gem_base[1] * gp,
                          self._gem_base[2] * gp)

        # легке похитування рук (коли не жестикулюють)
        if not self.arm_busy:
            for arm in self.arms:
                s = 1 if arm.base_rz > 0 else -1
                arm.rotation_z = arm.base_rz + math.sin(t * 1.6) * 2.5 * s

        # плавні вирази (брови + рот)
        bl, brow_r = self.brows
        bl.rotation_z = lerp(bl.rotation_z, self.brow_l_t, dt * 10)
        brow_r.rotation_z = lerp(brow_r.rotation_z, self.brow_r_t, dt * 10)
        if self.talk_t > 0:
            self.talk_t -= dt
            self.mouth.scale_y = 0.07 + abs(math.sin(t * 28)) * 0.13
            if self.talk_t <= 0:
                self.mouth.scale_y = 0.08
        else:
            self.mouth.scale_x = lerp(self.mouth.scale_x, self.mouth_w_t, dt * 10)
            self.mouth.y = lerp(self.mouth.y, self.mouth_y_t, dt * 10)

        # моргання (інколи подвійне)
        self.blink_t -= dt
        if self.blink_t <= 0 and self.blink_phase < 0:
            self.blink_phase = 0.0
        if self.blink_phase >= 0:
            self.blink_phase += dt * 6.0
            if self.blink_phase >= 1.0:
                self.blink_phase = -1.0
                self.blink_t = 0.14 if random.random() < 0.22 else random.uniform(2.5, 5.0)
                openness = 1.0
            else:
                openness = abs(self.blink_phase * 2.0 - 1.0)
            for eye in self.eyes:
                eye.scale_y = self.eye_sy * max(0.08, openness)

        # «роззирання» + розмір зіниць
        self.look_t -= dt
        if self.look_t <= 0:
            self.look_target = (random.uniform(-0.05, 0.05), random.uniform(-0.03, 0.03))
            self.look_t = random.uniform(1.2, 3.0)
        for pup in self.pupils:
            pup.x = lerp(pup.x, pup.base_x + self.look_target[0], dt * 4)
            pup.y = lerp(pup.y, pup.base_y + self.look_target[1], dt * 4)
            pup.scale = lerp(pup.scale_x, self.pupil_scale_t, dt * 8)

        # німб + хвіст-вихор
        self.halo.rotation_y += dt * self.spin
        for i, seg in enumerate(self.tail):
            seg.x = math.sin(t * 2.0 + i * 0.9) * (0.08 + 0.05 * i)
            seg.z = 0.05 + math.cos(t * 1.6 + i * 0.7) * 0.04 * i

        # частинки (швидші, коли «гаряче») + дим
        sp_mult = 1.0 + self.confidence_val * 1.2
        visible = int(4 + self.confidence_val * len(self.particles))
        for i, p in enumerate(self.particles):
            p.ang += dt * p.speed * sp_mult
            p.x = math.cos(p.ang) * p.rad
            p.y = math.sin(p.ang) * p.rad * 0.7 + 0.2
            p.visible = i < visible
        for e in self.embers:
            e.ph += dt * e.spd
            if e.ph >= 1.0:
                e.ph = 0.0
                e.side = -e.side
                e.x0 = e.side * random.uniform(0.5, 0.9)
            e.y = -1.2 + e.ph * 2.6
            e.x = e.x0 + math.sin(e.ph * 6) * 0.12
            e.scale = 0.12 + e.ph * 0.3
            e.alpha = max(0.0, 1.0 - e.ph)

        # випадкові спонтанні жести
        self.flourish_t -= dt
        if self.flourish_t <= 0:
            self.flourish_t = random.uniform(6.0, 11.0)
            self._flourish()
