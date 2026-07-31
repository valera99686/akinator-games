# -*- coding: utf-8 -*-
"""Збереження та завантаження бази ігор (з навчанням).

При першому запуску база береться зі стартового списку games_seed.py і
зберігається у games_data.json поруч із програмою. Далі гра читає й
дописує саме цей JSON — так вона «вчиться» новим іграм між запусками.
"""

import json
import os
import shutil

from games_seed import SEED_GAMES
from paths import writable_path, resource_path

DATA_FILE = writable_path("games_data.json")


def load_games():
    """Повертає список ігор. Якщо файлу ще немає — створює його зі SEED_GAMES."""
    # перший запуск .exe: перенести упаковану базу в записувану папку (поряд з .exe)
    if not os.path.exists(DATA_FILE):
        bundled = resource_path("games_data.json")
        if os.path.abspath(bundled) != os.path.abspath(DATA_FILE) and os.path.exists(bundled):
            try:
                shutil.copyfile(bundled, DATA_FILE)
            except OSError:
                pass

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and data:
                # підстраховка: переконуємось, що в кожної гри є потрібні поля
                for game in data:
                    game.setdefault("emoji", "🎮")
                    game.setdefault("traits", {})
                # домішуємо нові ігри з оновлення бази (вивчені гравцем зберігаються)
                existing = {g["name"].strip().lower() for g in data}
                added = False
                for sg in SEED_GAMES:
                    if sg["name"].strip().lower() not in existing:
                        data.append({"name": sg["name"], "emoji": sg["emoji"],
                                     "traits": dict(sg["traits"])})
                        added = True
                if added:
                    save_games(data)
                return data
        except (json.JSONDecodeError, OSError):
            pass  # пошкоджений файл — перестворимо зі стартової бази

    games = [{"name": g["name"], "emoji": g["emoji"], "traits": dict(g["traits"])}
             for g in SEED_GAMES]
    save_games(games)
    return games


def save_games(games):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(games, f, ensure_ascii=False, indent=2)


def find_game(games, name):
    name = name.strip().lower()
    for g in games:
        if g["name"].strip().lower() == name:
            return g
    return None


def add_or_update_game(games, name, traits, emoji="🎮"):
    """Додає нову гру або оновлює наявну (усереднюючи ознаки). Зберігає файл."""
    name = name.strip()
    if not name:
        return None

    existing = find_game(games, name)
    if existing is not None:
        for k, v in traits.items():
            if k in existing["traits"]:
                existing["traits"][k] = (existing["traits"][k] + v) / 2.0
            else:
                existing["traits"][k] = v
        save_games(games)
        return existing

    game = {"name": name, "emoji": emoji, "traits": dict(traits)}
    games.append(game)
    save_games(games)
    return game
