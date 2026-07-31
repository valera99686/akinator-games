# -*- coding: utf-8 -*-
"""Імпорт ігор з інтернету (безкоштовно, без ключів) у games_data.json.

Джерела:
  1) FreeToGame  — швидко й надійно, сотні безкоштовних онлайн-ігор;
  2) Wikidata    — тисячі найвідоміших ігор усіх жанрів (за популярністю).

Нові ігри ДОМІШУЮТЬСЯ; наявні та вивчені гравцем зберігаються.
Якщо якесь джерело недоступне — просто пропускається.

Запуск:
    py import_games.py            # FreeToGame + ~4000 з Wikidata
    py import_games.py 8000       # більше з Wikidata
    py import_games.py 0          # тільки FreeToGame (без Wikidata)
"""

import os
import sys
import json
import time
import urllib.parse
import urllib.request
import urllib.error

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import games_seed
from storage import load_games, save_games

UA = {"User-Agent": "AkinatorIgor/1.0 (game database importer)"}


# ----------------------------------------------------------- ознаки з тексту
def traits_from(genres, plats):
    g, p = genres.lower(), plats.lower()
    t = {k: 0.0 for k in games_seed._RARE_ZERO}
    if "shooter" in g:
        t["shooter"] = 1.0
    if "first-person" in g:
        t["fps"] = 1.0; t["shooter"] = 1.0
    if "role-playing" in g or "rpg" in g:
        t["rpg"] = 1.0
    if "moba" in g:
        t["esport"] = 1.0; t["multiplayer"] = 1.0; t["fantasy"] = 1.0
    if "racing" in g or "kart" in g:
        t["cars"] = 1.0
    if "fighting" in g or "beat" in g:
        t["fighting"] = 1.0
    if "horror" in g:
        t["horror"] = 1.0
    if "survival" in g or "sandbox" in g:
        t["sandbox"] = 1.0
    if "open world" in g:
        t["open_world"] = 1.0
    if "mmo" in g or "massively" in g:
        t["multiplayer"] = 1.0; t["open_world"] = 1.0; t["rpg"] = 1.0
    if "battle royale" in g:
        t["battle_royale"] = 1.0; t["multiplayer"] = 1.0
    if "social" in g:
        t["multiplayer"] = 1.0
    if "sport" in g:
        t["sport"] = 1.0
    if "fantasy" in g:
        t["fantasy"] = 1.0
    if "adventure" in g or "interactive" in g:
        t["story"] = 1.0
    if "card" in g:
        t["multiplayer"] = 1.0
    if "android" in p or "ios" in p or "iphone" in p or "mobile" in p:
        t["mobile"] = 1.0
    if "nintendo" in p or "game boy" in p or "wii" in p:
        t["nintendo"] = 1.0
    return t


def is_valid_name(name):
    if not (1 <= len(name) <= 60):
        return False
    return not any(name.startswith(b) for b in ("List of", "Category:", "Q"))


def _get(url, timeout=120):
    req = urllib.request.Request(url, headers={**UA,
                                 "Accept": "application/json, application/sparql-results+json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


# ----------------------------------------------------------- FreeToGame
def import_freetogame(games, existing):
    print("Джерело 1: FreeToGame ...")
    try:
        data = _get("https://www.freetogame.com/api/games", timeout=60)
    except Exception as e:
        print("  FreeToGame недоступний:", e)
        return 0
    added = 0
    for it in data:
        name = (it.get("title") or "").strip()
        if not is_valid_name(name) or name.lower() in existing:
            continue
        t = traits_from(it.get("genre") or "", it.get("platform") or "")
        t["free"] = 1.0
        games.append({"name": name, "emoji": "🎮", "traits": t})
        existing.add(name.lower())
        added += 1
    print(f"  додано: {added}")
    return added


# ----------------------------------------------------------- Wikidata
SPARQL = """
SELECT ?gameLabel
       (GROUP_CONCAT(DISTINCT ?gl; separator="|") AS ?genres)
       (GROUP_CONCAT(DISTINCT ?pl; separator="|") AS ?plats) ?sl
WHERE {
  ?game wdt:P31 wd:Q7889 .
  ?game wikibase:sitelinks ?sl .
  FILTER(?sl >= %d)
  OPTIONAL { ?game wdt:P136 ?g. ?g rdfs:label ?gl FILTER(LANG(?gl)="en"). }
  OPTIONAL { ?game wdt:P400 ?p. ?p rdfs:label ?pl FILTER(LANG(?pl)="en"). }
  ?game rdfs:label ?gameLabel FILTER(LANG(?gameLabel)="en").
}
GROUP BY ?gameLabel ?sl
ORDER BY DESC(?sl)
LIMIT %d
"""


def import_wikidata(games, existing, limit, min_sl, attempts=3, wait=65):
    if limit <= 0:
        return 0
    print(f"Джерело 2: Wikidata (до {limit}, поріг {min_sl}) ...")
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode(
        {"format": "json", "query": SPARQL % (min_sl, limit)})
    data = None
    for i in range(attempts):
        try:
            data = _get(url, timeout=180)
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < attempts - 1:
                print(f"  сервер зайнятий ({e.code}); пауза {wait} с, повтор {i + 1}/{attempts}...")
                time.sleep(wait)
            else:
                print("  Wikidata недоступна:", e, "(спробуй пізніше)")
                return 0
        except Exception as e:
            print("  Wikidata помилка:", e, "(спробуй пізніше)")
            return 0
    rows = data.get("results", {}).get("bindings", [])
    added = 0
    for row in rows:
        name = row.get("gameLabel", {}).get("value", "").strip()
        if not is_valid_name(name) or name.lower() in existing:
            continue
        t = traits_from(row.get("genres", {}).get("value", ""),
                        row.get("plats", {}).get("value", ""))
        games.append({"name": name, "emoji": "🎮", "traits": t})
        existing.add(name.lower())
        added += 1
    print(f"  додано: {added}")
    return added


# ----------------------------------------------------------- DBpedia
DBPEDIA = "https://dbpedia.org/sparql"
DBPEDIA_Q = """SELECT ?name
       (GROUP_CONCAT(DISTINCT ?gl; separator="|") AS ?genres)
       (GROUP_CONCAT(DISTINCT ?pl; separator="|") AS ?plats)
WHERE {
  ?game a dbo:VideoGame ; rdfs:label ?name . FILTER(LANG(?name)="en")
  OPTIONAL { ?game dbo:genre ?g . ?g rdfs:label ?gl . FILTER(LANG(?gl)="en") }
  OPTIONAL { ?game dbo:computingPlatform ?p . ?p rdfs:label ?pl . FILTER(LANG(?pl)="en") }
}
GROUP BY ?name
ORDER BY ?name
LIMIT %d OFFSET %d"""


def import_dbpedia(games, existing, total=40000, page=5000):
    print("Джерело: DBpedia ...")
    added, offset = 0, 0
    while offset < total:
        q = DBPEDIA_Q % (page, offset)
        url = DBPEDIA + "?" + urllib.parse.urlencode(
            {"query": q, "format": "application/sparql-results+json"})
        try:
            data = _get(url, timeout=180)
        except Exception as e:
            print("  DBpedia недоступна:", e)
            break
        rows = data.get("results", {}).get("bindings", [])
        if not rows:
            break
        for row in rows:
            name = row.get("name", {}).get("value", "").strip()
            if not is_valid_name(name) or name.lower() in existing:
                continue
            t = traits_from(row.get("genres", {}).get("value", ""),
                            row.get("plats", {}).get("value", ""))
            games.append({"name": name, "emoji": "🎮", "traits": t})
            existing.add(name.lower())
            added += 1
        offset += page
        if len(rows) < page:
            break
    print(f"  додано: {added}")
    return added


# ----------------------------------------------------------- RAWG (з ключем)
def traits_from_rawg(genres, tags, platforms, esrb):
    """RAWG дає багаті дані (жанри + теги + платформи + рейтинг) -> якісні ознаки."""
    text = (genres + " " + tags).lower()
    t = traits_from(text, platforms.lower())
    if any(x in text for x in ("multiplayer", "co-op", "pvp", "online", "massively")):
        t["multiplayer"] = 1.0
    if "singleplayer" in text or "single-player" in text or "single player" in text:
        t["offline_solo"] = 1.0
    if "first-person" in text and t.get("shooter"):
        t["fps"] = 1.0
    if "anime" in text:
        t["cartoon"] = 1.0
    if "pixel" in text:
        t["pixel"] = 1.0
    if "zombie" in text:
        t["zombies"] = 1.0
    if "space" in text:
        t["space"] = 1.0
    if "story rich" in text or "story-rich" in text:
        t["story"] = 1.0
    e = (esrb or "").lower()
    if "mature" in e or "adult" in e:
        t["mature"] = 1.0
    elif "everyone" in e or "kids" in e:
        t["mature"] = 0.0
    return t


def get_rawg_key():
    k = os.environ.get("RAWG_KEY", "").strip()
    if k:
        return k
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rawg_key.txt")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read().strip()
        except OSError:
            pass
    return ""


def import_rawg(games, existing, key, count=8000, ordering="-added"):
    print(f"Джерело: RAWG (до {count}) ...")
    added, fetched, page = 0, 0, 1
    while fetched < count:
        url = "https://api.rawg.io/api/games?" + urllib.parse.urlencode(
            {"key": key, "page": page, "page_size": 40, "ordering": ordering})
        try:
            data = _get(url, timeout=60)
        except urllib.error.HTTPError as e:
            if e.code == 401:
                print("  Невірний ключ RAWG (401). Перевір rawg_key.txt.")
            else:
                print("  RAWG помилка:", e)
            break
        except Exception as e:
            print("  RAWG помилка:", e)
            break
        results = data.get("results", [])
        if not results:
            break
        for it in results:
            fetched += 1
            name = (it.get("name") or "").strip()
            if not is_valid_name(name) or name.lower() in existing:
                continue
            genres = " ".join(x.get("name", "") for x in (it.get("genres") or []))
            tags = " ".join(x.get("name", "") for x in (it.get("tags") or [])[:25])
            plats = " ".join((x.get("platform") or {}).get("name", "")
                             for x in (it.get("platforms") or []))
            esrb = (it.get("esrb_rating") or {}).get("name", "") if it.get("esrb_rating") else ""
            games.append({"name": name, "emoji": "🎮",
                          "traits": traits_from_rawg(genres, tags, plats, esrb)})
            existing.add(name.lower())
            added += 1
        if not data.get("next"):
            break
        page += 1
        time.sleep(0.2)
    print(f"  додано: {added}")
    return added


def main():
    args = sys.argv[1:]
    games = load_games()
    existing = {g["name"].strip().lower() for g in games}
    before = len(games)

    if args and args[0].lower() == "rawg":
        key = get_rawg_key()
        count = int(args[1]) if len(args) > 1 else 8000
        if not key:
            print("Немає ключа RAWG.")
            print("1) Отримай безкоштовний ключ за хвилину: https://rawg.io/apidocs")
            print("2) Встав його у файл rawg_key.txt поряд із грою (лише ключ, без зайвого).")
            return
        import_rawg(games, existing, key, count)
    else:
        limit = int(args[0]) if args else 4000
        min_sl = int(args[1]) if len(args) > 1 else 8
        import_freetogame(games, existing)
        import_dbpedia(games, existing)
        import_wikidata(games, existing, limit, min_sl)
        key = get_rawg_key()
        if key:
            import_rawg(games, existing, key)

    save_games(games)
    print(f"\nРазом додано нових: {len(games) - before}")
    print(f"Усього ігор у базі: {len(games)}")


if __name__ == "__main__":
    main()
