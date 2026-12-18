import sys
import sqlite_vec
from src.db import get_conn
from src.embeddings import embed_texts

query = " ".join(sys.argv[1:]) or "cozy romance, career woman falls in love"
q = sqlite_vec.serialize_float32(embed_texts([query])[0].tolist())

conn = get_conn()
rows = conn.execute(
    """SELECT f.title, f.year, v.distance
       FROM (SELECT tmdb_id, distance FROM film_vec
             WHERE embedding MATCH ? AND k = 10) v
       JOIN films f ON f.tmdb_id = v.tmdb_id
       ORDER BY v.distance""", (q,)).fetchall()
for title, year, dist in rows:
    print(f"{title} ({year})  distance={dist:.3f}")