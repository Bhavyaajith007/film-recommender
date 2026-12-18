import json
import time
import requests
from src.config import TMDB_API_KEY
from src.db import init_db

BASE = "https://api.themoviedb.org/3"
session = requests.Session()

# English-language films from these countries. Add more codes with "|",
# e.g. "US|GB|CA|AU|IE", to widen the net.
ORIGIN_COUNTRIES = "US|GB"


def get(path, **params):
    params["api_key"] = TMDB_API_KEY
    for _ in range(3):
        r = session.get(f"{BASE}{path}", params=params, timeout=20)
        if r.status_code == 429:
            time.sleep(2)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"TMDB kept rate-limiting {path}")


def discover_ids(year, pages=1):
    """Romance AND Comedy films released in the given year."""
    ids = []
    for page in range(1, pages + 1):
        data = get(
            "/discover/movie",
            with_genres="10749,35",          # comma means AND
            with_original_language="en",
            with_origin_country=ORIGIN_COUNTRIES,
            primary_release_year=year,
            sort_by="popularity.desc",
            page=page,
            **{"vote_count.gte": 100},
        )
        ids += [m["id"] for m in data["results"]]
    return ids


def fetch_film(tmdb_id):
    d = get(f"/movie/{tmdb_id}", append_to_response="keywords")
    return {
        "tmdb_id": d["id"],
        "title": d["title"],
        "year": int(d["release_date"][:4]) if d.get("release_date") else None,
        "overview": d.get("overview") or "",
        "keywords": [k["name"] for k in d.get("keywords", {}).get("keywords", [])],
        "genres": [g["name"] for g in d.get("genres", [])],
        "origin_countries": d.get("origin_country", []),
        "popularity": d.get("popularity"),
    }


def main(start=1980, end=2009, pages=1):
    conn = init_db()
    for year in range(start, end + 1):
        for tmdb_id in discover_ids(year, pages):
            exists = conn.execute(
                "SELECT 1 FROM films WHERE tmdb_id=?", (tmdb_id,)
            ).fetchone()
            if exists:
                continue
            f = fetch_film(tmdb_id)
            if not f["overview"]:
                continue
            conn.execute(
                """INSERT INTO films(tmdb_id, title, year, overview, keywords,
                                     genres, origin_countries, popularity)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (f["tmdb_id"], f["title"], f["year"], f["overview"],
                 json.dumps(f["keywords"]), json.dumps(f["genres"]),
                 json.dumps(f["origin_countries"]), f["popularity"]),
            )
            time.sleep(0.05)
        conn.commit()
        print(f"{year} done")
    print("films in db:", conn.execute("SELECT COUNT(*) FROM films").fetchone()[0])


if __name__ == "__main__":
    main()