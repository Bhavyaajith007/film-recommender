CREATE TABLE IF NOT EXISTS films (
  tmdb_id           INTEGER PRIMARY KEY,
  title             TEXT NOT NULL,
  year              INTEGER,
  overview          TEXT,
  keywords          TEXT,   -- JSON array
  genres            TEXT,   -- JSON array
  origin_countries  TEXT,   -- JSON array
  popularity        REAL,
  tags              TEXT    -- JSON object
);

CREATE VIRTUAL TABLE IF NOT EXISTS film_vec USING vec0(
  tmdb_id INTEGER PRIMARY KEY,
  embedding FLOAT[384]
);

CREATE TABLE IF NOT EXISTS film_checks (
  tmdb_id INTEGER PRIMARY KEY REFERENCES films(tmdb_id),
  verdict TEXT NOT NULL CHECK (verdict IN ('safe','unsafe','unsure')),
  has_death_or_illness INTEGER,
  evidence TEXT,
  method TEXT,
  checked_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS watched (
  tmdb_id INTEGER PRIMARY KEY,
  title TEXT, rating INTEGER, watched_on TEXT
);

CREATE TABLE IF NOT EXISTS feedback (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tmdb_id INTEGER, note TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS my_platforms (
  provider_id INTEGER PRIMARY KEY, name TEXT
);

CREATE TABLE IF NOT EXISTS availability_cache (
  tmdb_id INTEGER, region TEXT, provider_id INTEGER, type TEXT,
  fetched_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (tmdb_id, region, provider_id, type)
);