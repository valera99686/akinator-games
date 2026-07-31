# -*- coding: utf-8 -*-
"""Акінатор Ігор — 3D-версія на ursina з неоновим джином, що реагує.

Джин (genie.py) живе у 3D-сцені й реагує на кожну відповідь та на «гарячість»
(близькість до розгадки). Кількість питань адаптивна (engine.py), у фіналі —
наводящі питання. Інтерфейс двомовний (UA/EN).

Запуск:  py main.py   (залежності: ursina, pillow)
Запасний 2D-варіант:  py main_tk.py
"""

from ursina import (Ursina, Entity, Button, Text, InputField, camera, window,
                    color, application, invoke, destroy, curve)

import art
import sound
from genie import Genie, tex
from engine import (AkinatorEngine, YES, PROBABLY_YES, DONT_KNOW, PROBABLY_NO, NO)
from storage import load_games, add_or_update_game
import i18n
from paths import resource_base
from pathlib import Path

FONT = "arial.ttf"      # шрифт із кирилицею (лежить у теці гри, ursina шукає тут)
GENIE_POS = (0, 1.75, 0)

# Кольори відповідей
C_YES, C_PYES, C_IDK = color.lime, color.cyan, color.gray
C_PNO, C_NO = color.orange, color.red
C_ACCENT = color.cyan
C_MAGENTA = color.magenta

# (ключ_тексту, значення, тип_реакції, колір)
ANSWERS = [
    ("ans_yes",  YES,          "yes",      C_YES),
    ("ans_pyes", PROBABLY_YES, "prob_yes", C_PYES),
    ("ans_idk",  DONT_KNOW,    "idk",      C_IDK),
    ("ans_pno",  PROBABLY_NO,  "prob_no",  C_PNO),
    ("ans_no",   NO,           "no",       C_NO),
]


def warmth(c):
    if c < 0.30:
        return "warm_cold", color.cyan
    if c < 0.55:
        return "warm_warm", color.yellow
    if c < 0.80:
        return "warm_hot", color.orange
    return "warm_burning", color.red


class Game:
    def __init__(self):
        self.lang = "ua"
        self.games = load_games()
        self.engine = AkinatorEngine(self.games)
        self.current_q = None
        self.guess_game = None
        self.win_n = 0
        self.thanks_name = ""
        self.ui = []
        self.name_field = None
        self._rerender = self.show_start
        self.sounds = sound.ensure_sounds()
        self._audio = []

        # фон у 3D-сцені (позаду джина, бо UI малюється поверх 3D) + персонаж
        self.bg = Entity(parent=camera, model="quad", texture=tex(art.cyber_bg()),
                         scale=(95, 55), z=60, color=color.white)
        self.genie = Genie(position=GENIE_POS, scale=0.85)

        # шапка (постійна)
        self.title = Text(i18n.t(self.lang, "title"), font=FONT, scale=1.9,
                          position=(0, 0.46), origin=(0, 0), color=color.cyan)
        self.lang_btn = Button(text=i18n.t(self.lang, "lang_button"), font=FONT,
                               scale=(0.09, 0.05), position=(0.8, 0.45),
                               color=color.violet, on_click=self.toggle_lang)

        self.show_start()

    # --------------------------------------------------------- утиліти UI
    def tr(self, key, **kw):
        return i18n.t(self.lang, key, **kw)

    def play(self, name):
        snd = self.sounds.get(name)
        if not snd:
            return
        try:
            from ursina import Audio
            self._audio.append(Audio(snd, autoplay=True, volume=0.6))
            self._audio = self._audio[-8:]
        except Exception:
            pass

    def _clear(self):
        for e in self.ui:
            destroy(e)
        self.ui = []
        self.name_field = None

    def _add(self, e):
        self.ui.append(e)
        return e

    def _panel(self, w, h, y, border=(40, 240, 255)):
        return self._add(Entity(parent=camera.ui, model="quad",
                                texture=tex(art.panel(640, 460, border=border)),
                                scale=(w, h), position=(0, y), z=0.2,
                                color=color.white))

    def _text(self, s, y, scale=1.0, x=0.0, col=color.white, wrap=36):
        return self._add(Text(s, font=FONT, scale=scale, position=(x, y),
                              origin=(0, 0), color=col, wordwrap=wrap))

    def _button(self, s, pos, scale, on_click, col, text_color=color.white):
        return self._add(Button(text=s, font=FONT, scale=scale, position=pos,
                                color=col, on_click=on_click, text_color=text_color))

    # ------------------------------------------------------------ старт
    def show_start(self):
        self._rerender = self.show_start
        self._clear()
        self.genie.thinking()
        self.genie.set_confidence(0.0)
        self._panel(1.15, 0.5, -0.2)
        self._text(self.tr("subtitle"), 0.0, scale=1.5, col=color.cyan)
        self._text(self.tr("hero_hint"), -0.12, scale=1.0, col=color.light_gray)
        self._button(self.tr("start"), (0, -0.32), (0.45, 0.07),
                     self.start_game, C_MAGENTA)

    def start_game(self):
        self.play("start")
        self.engine.reset()
        self.genie.set_confidence(0.0)
        self.genie.intro()
        self.next_step()

    # --------------------------------------------------------- ігровий цикл
    def next_step(self):
        if self.engine.should_guess():
            self.show_guess()
            return
        q = self.engine.next_question()
        if q is None:
            if self.engine.candidates_count() > 0:
                self.show_guess()
            else:
                self.show_lose()
            return
        self.current_q = q
        self.genie.thinking()
        self.show_question()

    # ------------------------------------------------------ екран питання
    def show_question(self):
        self._rerender = self.show_question
        self.genie.say()
        self._clear()
        self._panel(1.5, 0.62, -0.2)

        # шкала «близькості»
        c = self.engine.confidence()
        wkey, wcol = warmth(c)
        self._text(self.tr("warmth") + ": " + self.tr(wkey), 0.035, scale=0.85, col=wcol)
        self._add(Entity(parent=camera.ui, model="quad", color=color.dark_gray,
                         position=(0, 0.0), scale=(0.6, 0.02), z=0.1))
        self._add(Entity(parent=camera.ui, model="quad", color=wcol,
                         position=(-0.3, 0.0), scale=(0.6 * max(0.02, c), 0.02),
                         origin=(-0.5, 0), z=0.05))
        self._text(self.tr("candidates_short", n=self.engine.effective_candidates()),
                   -0.035, scale=0.7, col=color.light_gray)

        # питання
        self._text(self.current_q[self.lang], -0.10, scale=1.1,
                   col=color.white, wrap=42)

        # відповіді
        y = -0.18
        for key, value, kind, col in ANSWERS:
            self._button(self.tr(key), (0, y), (0.6, 0.05),
                         (lambda v=value, k=kind: self.on_answer(v, k)), col)
            y -= 0.062

        # назад
        back = self._button(self.tr("back"), (-0.5, -0.47), (0.2, 0.045),
                            self.on_back, color.gray)
        if not self.engine.can_undo():
            back.disabled = True
            back.color = color.dark_gray

    def on_answer(self, value, kind):
        self.engine.answer(self.current_q["key"], value)
        self.genie.react(kind)
        self.genie.set_confidence(self.engine.confidence())
        self.play("yes" if kind in ("yes", "prob_yes")
                  else "no" if kind in ("no", "prob_no") else "idk")
        self.next_step()

    def on_back(self):
        if not self.engine.can_undo():
            return
        self.engine.undo()
        self.genie.set_confidence(self.engine.confidence())
        self.next_step()

    # ----------------------------------------------------- екран здогаду
    def show_guess(self):
        self._rerender = self.show_guess
        game, _ = self.engine.make_guess()
        if game is None:
            self.show_lose()
            return
        self.guess_game = game
        self._clear()
        self.genie.guessing()
        self.play("guess")
        self.genie.set_confidence(max(self.engine.confidence(), 0.85))
        self._panel(1.1, 0.6, -0.2, border=(255, 60, 210))

        self._add(Entity(parent=camera.ui, model="quad",
                         texture=tex(art.emoji_img(game.get("emoji", "🎮"))),
                         scale=0.16, position=(0, 0.02), z=0.1))
        self._text(self.tr("guess_title"), -0.1, scale=1.0, col=color.cyan)
        self._text(game["name"], -0.17, scale=1.6, col=color.white, wrap=24)
        self._text(self.tr("guess_question"), -0.26, scale=0.95, col=color.light_gray)

        self._button(self.tr("guess_yes"), (-0.22, -0.36), (0.36, 0.07),
                     self.on_guess_yes, C_YES)
        self._button(self.tr("guess_no"), (0.22, -0.36), (0.36, 0.07),
                     self.on_guess_no, C_NO)

    def on_guess_yes(self):
        self.win_n = len(self.engine.asked)
        self.show_win()

    def on_guess_no(self):
        self.engine.reject_guess()
        self.genie.set_confidence(self.engine.confidence())
        if self.engine.no_candidates_left() or not self.engine.available_questions():
            self.show_lose()
        else:
            self.next_step()

    # ------------------------------------------------------ перемога
    def show_win(self):
        self._rerender = self.show_win
        self._clear()
        self.genie.celebrate()
        self.play("win")
        self._panel(1.0, 0.5, -0.2, border=(80, 255, 150))
        self._text(self.tr("win_title"), -0.05, scale=2.0, col=color.lime)
        self._text(self.tr("win_sub", n=self.win_n), -0.16, scale=1.0,
                   col=color.light_gray)
        self._button(self.tr("play_again"), (0, -0.32), (0.4, 0.07),
                     self.start_game, C_ACCENT)

    # ------------------------------------------------ програш / навчання
    def show_lose(self):
        self._rerender = self.show_lose
        self._clear()
        self.genie.give_up()
        self.play("lose")
        self._panel(1.2, 0.6, -0.2, border=(255, 70, 90))
        self._text(self.tr("lose_title"), 0.02, scale=1.7, col=color.red)
        self._text(self.tr("lose_sub"), -0.1, scale=0.95, col=color.light_gray, wrap=40)
        self.name_field = self._add(InputField(
            parent=camera.ui, position=(0, -0.24), scale=(0.6, 0.06)))
        self._button(self.tr("save_game"), (0, -0.36), (0.4, 0.07),
                     self.on_save, C_ACCENT)

    def on_save(self):
        name = (self.name_field.text if self.name_field else "").strip()
        if not name:
            return
        add_or_update_game(self.games, name, self.engine.traits_from_session())
        self.thanks_name = name
        self.genie.curious()
        self.show_thanks()

    # ------------------------------------------------------- подяка
    def show_thanks(self):
        self._rerender = self.show_thanks
        self._clear()
        self.genie.thinking()
        self._panel(1.1, 0.5, -0.2)
        self._text(self.tr("thanks_title"), 0.0, scale=1.8, col=color.cyan)
        self._text(self.tr("thanks_sub", name=self.thanks_name), -0.13, scale=1.0,
                   col=color.light_gray, wrap=34)
        self._button(self.tr("play_again"), (0, -0.32), (0.4, 0.07),
                     self.start_game, C_ACCENT)

    # ----------------------------------------------------- перемикач мови
    def toggle_lang(self):
        self.lang = "en" if self.lang == "ua" else "ua"
        self.title.text = self.tr("title")
        self.lang_btn.text = self.tr("lang_button")
        self._rerender()


if __name__ == "__main__":
    app = Ursina()
    application.asset_folder = Path(resource_base())   # щоб .exe знаходив шрифт і звуки
    window.title = "Акінатор Ігор"
    window.color = color.black
    for attr in ("fps_counter", "entity_counter", "collider_counter"):
        try:
            getattr(window, attr).enabled = False
        except Exception:
            pass
    try:
        window.exit_button.visible = False
    except Exception:
        pass
    Text.default_font = FONT
    camera.position = (0, 0, -16)
    camera.rotation = (0, 0, 0)
    camera.fov = 45

    Game()
    app.run()
