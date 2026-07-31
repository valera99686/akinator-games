# -*- coding: utf-8 -*-
"""Тексти інтерфейсу двома мовами (українська / англійська).

Тексти питань живуть у questions.py (поля 'ua'/'en'); тут — лише підписи UI.
Використання: i18n.t(lang, "key", name="...").
"""

STRINGS = {
    "ua": {
        "title": "Акінатор Ігор",
        "subtitle": "Загадай відеогру — і я її вгадаю!",
        "hero_hint": "Подумай про будь-яку відеогру й тисни «Почати».\nЯ ставитиму питання, а ти чесно відповідай.",
        "start": "Почати гру",
        "question_label": "Питання {n}",
        "candidates": "Можливих ігор: {n}",
        "thinking": "Хм, дай-но подумати…",
        "ans_yes": "Так",
        "ans_pyes": "Скоріше так",
        "ans_idk": "Не знаю",
        "ans_pno": "Скоріше ні",
        "ans_no": "Ні",
        "back": "← Назад",
        "guess_title": "Здається, я знаю!",
        "guess_question": "Ти загадав(ла) цю гру?",
        "guess_yes": "Так, саме її!",
        "guess_no": "Ні, не вгадав",
        "win_title": "Я виграв!",
        "win_sub": "Вгадав з {n} питань. Дякую за гру!",
        "play_again": "↻  Грати ще",
        "lose_title": "Твоя перемога!",
        "lose_sub": "Здаюся — не зміг вгадати.\nЯку гру ти загадав(ла)? Я її запам'ятаю.",
        "enter_game": "Введи назву гри…",
        "save_game": "Запам'ятати",
        "thanks_title": "Дякую!",
        "thanks_sub": "Тепер я знатиму «{name}».\nЗіграймо ще раз!",
        "lang_button": "EN",
        "warmth": "Близькість",
        "warm_cold": "Холодно",
        "warm_warm": "Тепліше",
        "warm_hot": "Гаряче",
        "warm_burning": "Майже вгадав!",
        "candidates_short": "Кандидатів: {n}",
        "genie_thinking": "Дай подумати…",
        "genie_idea": "О, здається, я знаю!",
    },
    "en": {
        "title": "Game Akinator",
        "subtitle": "Think of a video game — I'll guess it!",
        "hero_hint": "Think of any video game and press “Start”.\nI'll ask questions — just answer honestly.",
        "start": "Start game",
        "question_label": "Question {n}",
        "candidates": "Possible games: {n}",
        "thinking": "Hmm, let me think…",
        "ans_yes": "Yes",
        "ans_pyes": "Probably yes",
        "ans_idk": "Don't know",
        "ans_pno": "Probably no",
        "ans_no": "No",
        "back": "← Back",
        "guess_title": "I think I know!",
        "guess_question": "Is this the game you picked?",
        "guess_yes": "Yes, that's it!",
        "guess_no": "No, wrong",
        "win_title": "I win!",
        "win_sub": "Guessed in {n} questions. Thanks for playing!",
        "play_again": "↻  Play again",
        "lose_title": "You win!",
        "lose_sub": "I give up — couldn't guess it.\nWhich game did you pick? I'll remember it.",
        "enter_game": "Type the game's name…",
        "save_game": "Remember it",
        "thanks_title": "Thank you!",
        "thanks_sub": "Now I'll know “{name}”.\nLet's play again!",
        "lang_button": "UA",
        "warmth": "Closeness",
        "warm_cold": "Cold",
        "warm_warm": "Warmer",
        "warm_hot": "Hot",
        "warm_burning": "Almost got it!",
        "candidates_short": "Candidates: {n}",
        "genie_thinking": "Let me think…",
        "genie_idea": "Oh, I think I know!",
    },
}


def t(lang, key, **kwargs):
    table = STRINGS.get(lang, STRINGS["ua"])
    text = table.get(key, STRINGS["ua"].get(key, key))
    return text.format(**kwargs) if kwargs else text
