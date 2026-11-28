-- Outbound click log for workers/outbound. One row per external click from a
-- page on shobyde.com. No cookie, no visitor id, no IP address.
CREATE TABLE IF NOT EXISTS clicks (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  ts       INTEGER NOT NULL,           -- epoch milliseconds
  link     TEXT    NOT NULL,           -- absolute destination URL
  host     TEXT    NOT NULL,           -- destination hostname
  page     TEXT    NOT NULL DEFAULT '',-- path of the page that was left
  referrer TEXT    NOT NULL DEFAULT '',
  ua       TEXT    NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS clicks_ts ON clicks (ts);
CREATE INDEX IF NOT EXISTS clicks_host ON clicks (host);
CREATE INDEX IF NOT EXISTS clicks_link ON clicks (link);
