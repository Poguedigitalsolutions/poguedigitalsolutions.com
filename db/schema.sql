-- Blog comments. Apply with:
--   npx wrangler d1 execute pds-comments --remote --file db/schema.sql
CREATE TABLE IF NOT EXISTS comments (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  slug       TEXT NOT NULL,
  author     TEXT NOT NULL,
  email      TEXT,
  body       TEXT NOT NULL,
  status     TEXT NOT NULL DEFAULT 'pending',  -- pending | approved | spam
  ip_hash    TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_comments_slug_status ON comments (slug, status, created_at);
CREATE INDEX IF NOT EXISTS idx_comments_ip_time ON comments (ip_hash, created_at);

-- Amazon link clicks (cookie-free). One row per click: which page, which product, which tag, which day.
-- Nothing about the visitor is stored: no IP, no cookie, no browser details, no time of day.
CREATE TABLE IF NOT EXISTS link_clicks (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  page  TEXT NOT NULL,                       -- path the click came from, e.g. /blog/how-to-ask-ai-the-right-question
  item  TEXT NOT NULL,                       -- Amazon ASIN, or amzn.to/<code> or link.amazon/<code>
  tag   TEXT,                                -- Associates tracking ID in the link, e.g. blog0ce1f-20
  day   TEXT NOT NULL DEFAULT (date('now'))  -- UTC date only
);
CREATE INDEX IF NOT EXISTS idx_link_clicks_day ON link_clicks (day);

-- Contact form messages (functions/api/contact.js also creates this table on first use).
CREATE TABLE IF NOT EXISTS messages (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  name       TEXT NOT NULL,
  email      TEXT NOT NULL,
  topic      TEXT NOT NULL,
  body       TEXT NOT NULL,
  status     TEXT NOT NULL DEFAULT 'new',  -- new | read
  ip_hash    TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Free offers and next steps (cookie-free). One row per click on a link to an offer, or per signup
-- form sent. functions/api/event.js also creates this table on first use.
-- Nothing about the visitor is stored: no IP, no cookie, no browser details, no time of day.
CREATE TABLE IF NOT EXISTS offer_events (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  kind  TEXT NOT NULL,                       -- click | signup
  page  TEXT NOT NULL,                       -- page the reader was on (for a signup: the page that led to the form)
  offer TEXT NOT NULL,                       -- quick-check | assessments | subscribe | strategy-call | contact
  pos   TEXT NOT NULL,                       -- top | body | end | nav | footer | page | box | direct
  src   TEXT,                                -- tag the visit arrived with, e.g. linkedin/teaser (null when untagged)
  day   TEXT NOT NULL DEFAULT (date('now'))  -- UTC date only
);

-- Arrivals through tagged links from other sites (cookie-free). One row per tagged visit.
-- functions/api/event.js also creates this table on first use.
CREATE TABLE IF NOT EXISTS arrivals (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  page    TEXT NOT NULL,                       -- landing page, e.g. /blog/build-your-why
  source  TEXT NOT NULL,                       -- utm_source: linkedin, medium, substack, facebook, x, ...
  medium  TEXT,                                -- utm_medium: teaser, article, email, note, pitch
  content TEXT,                                -- utm_content, optional
  day     TEXT NOT NULL DEFAULT (date('now'))  -- UTC date only
);
