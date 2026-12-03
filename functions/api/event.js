// Cookie-free counts for free offers and tagged links. Called by js/site.js with navigator.sendBeacon.
//
//   POST /api/event  {type:"offer", kind:"click"|"signup", page, offer, pos, src}  -> 204
//     A click on a link to a free offer or next step (Quick Check, assessments, blog signup, contact,
//     strategy call), or a signup form being sent. Stores which offer, which page, where on the page,
//     and the tag the visit arrived with (if any).
//
//   POST /api/event  {type:"arrive", page, source, medium, content}                -> 204
//     A visit that came in through a tagged link from another site (utm_source / utm_medium).
//     Stores the landing page and the tag.
//
// Nothing about the visitor is kept: no IP, no cookie, no browser details, no time of day.
// Report: /clicks-admin (functions/api/admin/clicks.js). Both tables are created on first use.

const PAGE = /^\/[a-z0-9/_-]{0,160}$/;
const WORD = /^[a-z0-9][a-z0-9._-]{0,39}$/;
const SRC = /^[a-z0-9][a-z0-9._-]{0,39}(\/[a-z0-9][a-z0-9._-]{0,39})?$/;
const OFFERS = new Set(["quick-check", "assessments", "subscribe", "strategy-call", "contact"]);
const POSITIONS = new Set(["top", "body", "end", "nav", "footer", "page", "box", "direct"]);
const KINDS = new Set(["click", "signup"]);

export const OFFER_EVENTS_TABLE = `CREATE TABLE IF NOT EXISTS offer_events (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  kind  TEXT NOT NULL,
  page  TEXT NOT NULL,
  offer TEXT NOT NULL,
  pos   TEXT NOT NULL,
  src   TEXT,
  day   TEXT NOT NULL DEFAULT (date('now'))
)`;

export const ARRIVALS_TABLE = `CREATE TABLE IF NOT EXISTS arrivals (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  page    TEXT NOT NULL,
  source  TEXT NOT NULL,
  medium  TEXT,
  content TEXT,
  day     TEXT NOT NULL DEFAULT (date('now'))
)`;

const done = (status = 204) => new Response(null, { status, headers: { "cache-control": "no-store" } });

const cleanPage = (v) => String(v || "").toLowerCase().replace(/\/+$/, "") || "/";
const word = (v) => (v ? String(v).toLowerCase() : null);

// Run the insert; if the table does not exist yet, create it and try once more.
async function insert(db, table, sql, binds) {
  try {
    await db.prepare(sql).bind(...binds).run();
  } catch (err) {
    await db.prepare(table).run();
    await db.prepare(sql).bind(...binds).run();
  }
}

export async function onRequestPost({ request, env }) {
  // Only accept events sent from this site's own pages.
  const origin = request.headers.get("origin");
  if (origin && new URL(origin).host !== new URL(request.url).host) return done(403);

  let data;
  try {
    data = JSON.parse(await request.text());
  } catch {
    return done(400);
  }
  if (!data || typeof data !== "object") return done(400);
  const page = cleanPage(data.page);
  if (!PAGE.test(page)) return done(400);

  if (data.type === "offer") {
    const kind = String(data.kind || ""), offer = String(data.offer || ""), pos = String(data.pos || "");
    const src = word(data.src);
    if (!KINDS.has(kind) || !OFFERS.has(offer) || !POSITIONS.has(pos) || (src && !SRC.test(src))) return done(400);
    await insert(env.COMMENTS_DB, OFFER_EVENTS_TABLE,
      "INSERT INTO offer_events (kind, page, offer, pos, src) VALUES (?, ?, ?, ?, ?)", [kind, page, offer, pos, src]);
    return done();
  }

  if (data.type === "arrive") {
    const source = word(data.source), medium = word(data.medium), content = word(data.content);
    if (!source || !WORD.test(source) || (medium && !WORD.test(medium)) || (content && !WORD.test(content))) return done(400);
    await insert(env.COMMENTS_DB, ARRIVALS_TABLE,
      "INSERT INTO arrivals (page, source, medium, content) VALUES (?, ?, ?, ?)", [page, source, medium, content]);
    return done();
  }

  return done(400);
}
