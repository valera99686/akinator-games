# -*- coding: utf-8 -*-
"""Список питань джина.

Кожне питання має:
  key — ключ ознаки (використовується і в базі ігор games_seed.py),
  ua / en — текст питання двома мовами.

Рушій (engine.py) узагальнений: щоб додати нове питання, достатньо
дописати рядок сюди і вказати цю ознаку в іграх. Якщо в гри ознака не
задана — вона вважається «невідомою» (0.5).
"""

QUESTIONS = [
    {"key": "multiplayer", "ua": "Чи можна грати разом з іншими гравцями онлайн?",
     "en": "Can you play online with other players?"},
    {"key": "free", "ua": "Чи ця гра безкоштовна?",
     "en": "Is the game free-to-play?"},
    {"key": "mobile", "ua": "Чи можна грати в неї на телефоні?",
     "en": "Can you play it on a phone?"},
    {"key": "shooter", "ua": "Чи є в грі стрілянина та зброя?",
     "en": "Does the game involve shooting and guns?"},
    {"key": "open_world", "ua": "Чи має гра великий відкритий світ?",
     "en": "Does the game have a big open world?"},
    {"key": "building", "ua": "Чи можна в грі будувати або крафтити речі?",
     "en": "Can you build or craft things in the game?"},
    {"key": "fantasy", "ua": "Чи дія відбувається у фентезійному світі (магія, дракони)?",
     "en": "Is it set in a fantasy world (magic, dragons)?"},
    {"key": "fps", "ua": "Чи це гра від першої особи?",
     "en": "Is it a first-person game?"},
    {"key": "cars", "ua": "Чи є в грі машини або перегони?",
     "en": "Does the game feature cars or racing?"},
    {"key": "story", "ua": "Чи має гра сильний сюжет та одиночну кампанію?",
     "en": "Does it have a strong story and single-player campaign?"},
    {"key": "esport", "ua": "Чи це популярна кіберспортивна гра?",
     "en": "Is it a popular esport?"},
    {"key": "sandbox", "ua": "Чи це пісочниця, де немає чіткої кінцевої мети?",
     "en": "Is it a sandbox with no fixed goal?"},
    {"key": "horror", "ua": "Чи це страшна гра (хорор)?",
     "en": "Is it a horror game?"},
    {"key": "old", "ua": "Чи вийшла гра до 2010 року (вважається класикою)?",
     "en": "Was it released before 2010 (a classic)?"},
    {"key": "pixel", "ua": "Чи має гра піксельну або ретро-графіку?",
     "en": "Does it have pixel or retro graphics?"},
    {"key": "battle_royale", "ua": "Чи це батл-рояль (виживає останній)?",
     "en": "Is it a battle royale (last one standing)?"},
    {"key": "sport", "ua": "Чи це спортивний симулятор (футбол, баскетбол тощо)?",
     "en": "Is it a sports game (football, basketball, etc.)?"},
    {"key": "cartoon", "ua": "Чи має гра мультяшний або аніме-стиль?",
     "en": "Does it have a cartoonish or anime art style?"},
    {"key": "fighting", "ua": "Чи це файтинг (бійки один на один)?",
     "en": "Is it a fighting game (one-on-one battles)?"},
    {"key": "rpg", "ua": "Чи можна прокачувати персонажа (RPG-елементи)?",
     "en": "Can you level up a character (RPG elements)?"},
    {"key": "nintendo", "ua": "Чи це гра від Nintendo?",
     "en": "Is it a Nintendo game?"},
    {"key": "space", "ua": "Чи дія відбувається в космосі?",
     "en": "Is it set in space?"},
    {"key": "zombies", "ua": "Чи є в грі зомбі?",
     "en": "Are there zombies in the game?"},
    {"key": "mature", "ua": "Чи це гра 18+ (жорстока, з насильством)?",
     "en": "Is it an 18+ (violent) game?"},
    {"key": "offline_solo", "ua": "Чи можна повноцінно гратися наодинці офлайн?",
     "en": "Can you fully play it solo offline?"},
]

# Зручний доступ: key -> словник питання
QUESTION_BY_KEY = {q["key"]: q for q in QUESTIONS}
