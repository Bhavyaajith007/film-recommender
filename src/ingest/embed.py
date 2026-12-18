import json
import sqlite_vec
from src.db import get_conn
from src.embeddings import embed_texts


def film_text(row):
    _, title, year, overview, keywords, genres = row
    return (f"{title} ({year}). Genres: {', '.join(json.loads(genres))}. "
            f"Keywords: {', '.join(json.loads(keywords))}. {overview}")


def main():
    conn = get_conn()
    rows = conn.execute(
        """SELECT tmdb_id, title, year, overview, keywords, genres FROM films
           WHERE tmdb_id NOT IN (SELECT tmdb_id FROM film_vec)"""
    ).fetchall()
    if not rows:
        print("nothing to embed")
        return
    vecs = embed_texts([film_text(r) for r in rows])
    for r, v in zip(rows, vecs):
        conn.execute("INSERT INTO film_vec(tmdb_id, embedding) VALUES (?, ?)",
                     (r[0], sqlite_vec.serialize_float32(v.tolist())))
    conn.commit()
    print("embedded:", len(rows))


if __name__ == "__main__":
    main()