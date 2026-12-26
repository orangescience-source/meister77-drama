-- K-DRAMA FOREST Cloudflare D1 스키마 (개인정보 ZERO · 익명 감상평 · 실시간 조회수)
CREATE TABLE IF NOT EXISTS reviews (
  id TEXT PRIMARY KEY,
  slug TEXT NOT NULL,
  nick TEXT NOT NULL,
  rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
  points TEXT DEFAULT '[]',
  spoiler INTEGER DEFAULT 0,
  body TEXT NOT NULL,
  lang TEXT DEFAULT 'ko',
  reports INTEGER DEFAULT 0,
  hidden INTEGER DEFAULT 0,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reviews_slug ON reviews(slug, hidden, created_at DESC);

CREATE TABLE IF NOT EXISTS page_views (
  path TEXT PRIMARY KEY,
  views INTEGER NOT NULL DEFAULT 0
);
