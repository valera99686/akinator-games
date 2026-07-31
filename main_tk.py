# -*- coding: utf-8 -*-
"""Акінатор Ігор — графічний інтерфейс (CustomTkinter).

Джин вгадує відеогру, яку ти загадав, ставлячи питання. Якщо не вгадає —
запам'ятає твою гру. Інтерфейс двомовний (UA/EN), перемикач — у шапці.

Запуск:  py main.py   (залежності: customtkinter, pillow)
"""

import sys

try:
    import customtkinter as ctk
except ImportError:
    sys.exit(
        "Не встановлено бібліотеку 'customtkinter'.\n"
        "Встанови залежності командою:  py -m pip install customtkinter pillow\n"
        "або просто запусти файл «Грати.bat»."
    )

from PIL import Image, ImageDraw, ImageFont

from engine import AkinatorEngine, YES, PROBABLY_YES, DONT_KNOW, PROBABLY_NO, NO
from storage import load_games, add_or_update_game
import i18n

# ----------------------------------------------------------------- палітра
BG        = "#16131F"   # тло
CARD      = "#241F36"   # картки
CARD_SOFT = "#2E2747"   # світліша картка
GRAD_L    = (91, 33, 182)    # #5B21B6 — лівий край градієнта шапки
GRAD_R    = (139, 92, 246)   # #8B5CF6 — правий край
ACCENT    = "#8B5CF6"
ACCENT_H  = "#7C3AED"
TEXT_DIM  = "#B7AED1"

GREEN,  GREEN_H  = "#22A06B", "#1B8457"
TEAL,   TEAL_H   = "#3FA796", "#33897C"
GRAY,   GRAY_H   = "#5A5570", "#6B6685"
ORANGE, ORANGE_H = "#E08A3C", "#C5742B"
RED,    RED_H    = "#D64545", "#B83A3A"

# шрифти Windows для малювання тексту на банері (Pillow)
EMOJI_FONT = r"C:\Windows\Fonts\seguiemj.ttf"
UI_REG     = r"C:\Windows\Fonts\segoeui.ttf"
UI_BOLD    = r"C:\Windows\Fonts\segoeuib.ttf"


def _truetype(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def emoji_image(char, px):
    """Малює кольоровий emoji у CTkImage (Tk сам кольорові emoji не вміє)."""
    img = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(EMOJI_FONT, int(px * 0.92))
        d.text((px / 2, px / 2), char, font=font, anchor="mm", embedded_color=True)
    except (OSError, TypeError):
        d.text((px / 2, px / 2), char, anchor="mm", fill="white")
    return ctk.CTkImage(light_image=img, dark_image=img, size=(px, px))


def gradient(w, h, c1, c2):
    """Горизонтальний градієнт від c1 до c2 (PIL RGB image)."""
    w = max(1, int(w))
    img = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(img)
    for x in range(w):
        f = x / max(1, w - 1)
        col = tuple(int(c1[k] + (c2[k] - c1[k]) * f) for k in range(3))
        d.line([(x, 0), (x, h)], fill=col)
    return img


class App(ctk.CTk):
    HEADER_H = 132

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")

        self.lang = "ua"
        self.games = load_games()
        self.engine = AkinatorEngine(self.games)
        self.qcount = 0
        self.current_question = None
        self._guess_game = None
        self._win_n = 0
        self._thanks_name = ""
        self._img_refs = []
        self._banner_w = 0

        self.title("Акінатор Ігор")
        self.geometry("900x680")
        self.minsize(820, 620)
        self.configure(fg_color=BG)

        self._build_header()
        self.container = ctk.CTkFrame(self, fg_color=BG)
        self.container.pack(fill="both", expand=True)

        self._rerender = self.show_start
        self.show_start()

    # ---------------------------------------------------------- утиліти
    def tr(self, key, **kw):
        return i18n.t(self.lang, key, **kw)

    def font(self, size, bold=False):
        return ctk.CTkFont(family="Segoe UI", size=size, weight="bold" if bold else "normal")

    def _img(self, char, px):
        im = emoji_image(char, px)
        self._img_refs.append(im)
        return im

    # ------------------------------------------------------------ шапка
    def _build_header(self):
        self.header = ctk.CTkFrame(self, height=self.HEADER_H, corner_radius=0,
                                   fg_color=("#5B21B6", "#5B21B6"))
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        self.banner = ctk.CTkLabel(self.header, text="")
        self.banner.place(x=0, y=0, relwidth=1, relheight=1)

        self.lang_btn = ctk.CTkButton(
            self.header, text=self.tr("lang_button"), width=58, height=34,
            corner_radius=17, fg_color="#FFFFFF", text_color="#5B21B6",
            hover_color="#EDE7FF", font=self.font(15, bold=True),
            command=self.toggle_lang)
        self.lang_btn.place(relx=0.97, rely=0.5, anchor="e")

        self.header.bind("<Configure>", self._on_header_resize)

    def _on_header_resize(self, event):
        if abs(event.width - self._banner_w) < 2:
            return
        self._make_banner(event.width)

    def _make_banner(self, w):
        self._banner_w = w
        h = self.HEADER_H
        img = gradient(w, h, GRAD_L, GRAD_R)
        d = ImageDraw.Draw(img)
        # джин
        try:
            ef = ImageFont.truetype(EMOJI_FONT, 66)
            d.text((44, h // 2), "🧞", font=ef, anchor="lm", embedded_color=True)
        except (OSError, TypeError):
            pass
        # заголовок + підзаголовок
        d.text((124, h // 2 - 16), self.tr("title"),
               font=_truetype(UI_BOLD, 33), anchor="lm", fill="white")
        d.text((126, h // 2 + 22), self.tr("subtitle"),
               font=_truetype(UI_REG, 16), anchor="lm", fill=(228, 219, 255))
        im = ctk.CTkImage(light_image=img, dark_image=img, size=(w, h))
        self._banner_img = im
        self.banner.configure(image=im)

    def toggle_lang(self):
        self.lang = "en" if self.lang == "ua" else "ua"
        self.lang_btn.configure(text=self.tr("lang_button"))
        self._make_banner(self._banner_w or 900)
        self._rerender()

    # --------------------------------------------------- екрани (каркас)
    def _new_screen(self):
        for w in self.container.winfo_children():
            w.destroy()
        self._img_refs.clear()
        wrap = ctk.CTkFrame(self.container, fg_color="transparent")
        wrap.place(relx=0.5, rely=0.5, anchor="center")
        return wrap

    def _card(self, parent, width=560):
        card = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=26, width=width)
        card.pack()
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=46, pady=40)
        return inner

    def _pill(self, parent, text, command, fg, hover, width=440, height=50, bold=True):
        return ctk.CTkButton(parent, text=text, command=command, width=width,
                             height=height, corner_radius=height // 2, fg_color=fg,
                             hover_color=hover, font=self.font(17, bold=bold),
                             text_color="white")

    # ------------------------------------------------------- екран: старт
    def show_start(self):
        self._rerender = self.show_start
        wrap = self._new_screen()
        inner = self._card(wrap)

        ctk.CTkLabel(inner, text="", image=self._img("🧞", 120)).pack(pady=(4, 10))
        ctk.CTkLabel(inner, text=self.tr("subtitle"), font=self.font(24, bold=True),
                     text_color="white").pack(pady=(0, 8))
        ctk.CTkLabel(inner, text=self.tr("hero_hint"), font=self.font(15),
                     text_color=TEXT_DIM, justify="center").pack(pady=(0, 26))
        self._pill(inner, self.tr("start"), self.start_game, ACCENT, ACCENT_H,
                   width=300, height=56).pack()

    def start_game(self):
        self.engine.reset()
        self.qcount = 0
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
        self.current_question = q
        self.show_question()

    # ---------------------------------------------------- екран: питання
    def show_question(self):
        self._rerender = self.show_question
        wrap = self._new_screen()
        inner = self._card(wrap, width=600)

        ctk.CTkLabel(inner, text=self.tr("question_label", n=self.qcount + 1),
                     font=self.font(14, bold=True), text_color=ACCENT).pack()

        bar = ctk.CTkProgressBar(inner, width=180, height=6, corner_radius=3,
                                 progress_color=ACCENT, fg_color=CARD_SOFT)
        bar.set(min(1.0, self.engine.top_game()[1]))
        bar.pack(pady=(8, 2))
        ctk.CTkLabel(inner, text=self.tr("candidates", n=self.engine.candidates_count()),
                     font=self.font(12), text_color=TEXT_DIM).pack(pady=(0, 18))

        ctk.CTkLabel(inner, text=self.current_question[self.lang],
                     font=self.font(22, bold=True), text_color="white",
                     wraplength=460, justify="center").pack(pady=(0, 26))

        answers = [
            ("ans_yes",  YES,          GREEN,  GREEN_H),
            ("ans_pyes", PROBABLY_YES, TEAL,   TEAL_H),
            ("ans_idk",  DONT_KNOW,    GRAY,   GRAY_H),
            ("ans_pno",  PROBABLY_NO,  ORANGE, ORANGE_H),
            ("ans_no",   NO,           RED,    RED_H),
        ]
        for key, value, fg, hover in answers:
            self._pill(inner, self.tr(key), lambda v=value: self.on_answer(v),
                       fg, hover, width=460, height=48).pack(pady=5)

        back = ctk.CTkButton(
            inner, text=self.tr("back"), command=self.on_back, width=140, height=36,
            corner_radius=18, fg_color="transparent", hover_color=CARD_SOFT,
            border_width=1, border_color=GRAY, text_color=TEXT_DIM,
            font=self.font(14))
        if not self.engine.can_undo():
            back.configure(state="disabled")
        back.pack(pady=(18, 0))

    def on_answer(self, value):
        self.engine.answer(self.current_question["key"], value)
        self.qcount = len(self.engine.asked)
        self.next_step()

    def on_back(self):
        self.engine.undo()
        self.qcount = len(self.engine.asked)
        self.next_step()

    # ----------------------------------------------------- екран: здогад
    def show_guess(self):
        self._rerender = self.show_guess
        game, _ = self.engine.make_guess()
        if game is None:
            self.show_lose()
            return
        self._guess_game = game
        wrap = self._new_screen()
        inner = self._card(wrap)

        ctk.CTkLabel(inner, text="", image=self._img(game.get("emoji", "🎮"), 96)
                     ).pack(pady=(0, 6))
        ctk.CTkLabel(inner, text=self.tr("guess_title"), font=self.font(15),
                     text_color=ACCENT).pack()
        ctk.CTkLabel(inner, text=game["name"], font=self.font(30, bold=True),
                     text_color="white", wraplength=460, justify="center").pack(pady=(2, 6))
        ctk.CTkLabel(inner, text=self.tr("guess_question"), font=self.font(15),
                     text_color=TEXT_DIM).pack(pady=(0, 24))

        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack()
        self._pill(row, self.tr("guess_yes"), self.on_guess_yes, GREEN, GREEN_H,
                   width=210, height=52).pack(side="left", padx=8)
        self._pill(row, self.tr("guess_no"), self.on_guess_no, RED, RED_H,
                   width=210, height=52).pack(side="left", padx=8)

    def on_guess_yes(self):
        self._win_n = self.qcount
        self.show_win()

    def on_guess_no(self):
        self.engine.reject_guess()
        if self.engine.no_candidates_left() or not self.engine.available_questions():
            self.show_lose()
        else:
            self.next_step()

    # ------------------------------------------------------ екран: перемога
    def show_win(self):
        self._rerender = self.show_win
        wrap = self._new_screen()
        inner = self._card(wrap)
        ctk.CTkLabel(inner, text="", image=self._img("🎉", 104)).pack(pady=(0, 8))
        ctk.CTkLabel(inner, text=self.tr("win_title"), font=self.font(30, bold=True),
                     text_color="white").pack()
        ctk.CTkLabel(inner, text=self.tr("win_sub", n=self._win_n), font=self.font(15),
                     text_color=TEXT_DIM).pack(pady=(6, 26))
        self._pill(inner, self.tr("play_again"), self.start_game, ACCENT, ACCENT_H,
                   width=240, height=52).pack()

    # ----------------------------------------------- екран: програш/навчання
    def show_lose(self):
        self._rerender = self.show_lose
        wrap = self._new_screen()
        inner = self._card(wrap)
        ctk.CTkLabel(inner, text="", image=self._img("🤖", 96)).pack(pady=(0, 6))
        ctk.CTkLabel(inner, text=self.tr("lose_title"), font=self.font(28, bold=True),
                     text_color="white").pack()
        ctk.CTkLabel(inner, text=self.tr("lose_sub"), font=self.font(15),
                     text_color=TEXT_DIM, justify="center").pack(pady=(8, 22))

        self.name_entry = ctk.CTkEntry(
            inner, placeholder_text=self.tr("enter_game"), width=380, height=46,
            corner_radius=23, font=self.font(16), fg_color=CARD_SOFT,
            border_color=ACCENT, border_width=1)
        self.name_entry.pack(pady=(0, 16))
        self.name_entry.bind("<Return>", lambda e: self.on_save())
        self.name_entry.focus_set()

        self._pill(inner, self.tr("save_game"), self.on_save, ACCENT, ACCENT_H,
                   width=240, height=50).pack()

    def on_save(self):
        name = self.name_entry.get().strip()
        if not name:
            self.name_entry.configure(border_color=RED)
            return
        add_or_update_game(self.games, name, self.engine.traits_from_session())
        self._thanks_name = name
        self.show_thanks()

    # ------------------------------------------------------- екран: подяка
    def show_thanks(self):
        self._rerender = self.show_thanks
        wrap = self._new_screen()
        inner = self._card(wrap)
        ctk.CTkLabel(inner, text="", image=self._img("✅", 96)).pack(pady=(0, 8))
        ctk.CTkLabel(inner, text=self.tr("thanks_title"), font=self.font(28, bold=True),
                     text_color="white").pack()
        ctk.CTkLabel(inner, text=self.tr("thanks_sub", name=self._thanks_name),
                     font=self.font(15), text_color=TEXT_DIM, justify="center"
                     ).pack(pady=(8, 26))
        self._pill(inner, self.tr("play_again"), self.start_game, ACCENT, ACCENT_H,
                   width=240, height=52).pack()


if __name__ == "__main__":
    App().mainloop()
