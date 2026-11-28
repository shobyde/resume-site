# Outbound click tracking

Every external link on shobyde.com reports one row when it is clicked. The site
is static on Cloudflare Pages, so the collector is a Worker with a single route,
`shobyde.com/api/out`, writing to a D1 table. No cookie, no visitor id, and no
IP address is stored: a row is the destination URL, the page it was clicked
from, the referrer, a user-agent string, and a timestamp.

```
browser click ──sendBeacon──▶ /api/out (worker) ──waitUntil──▶ D1: clicks
```

- `public/assets/outbound.js` — the beacon. Loaded by the SPA (`index.html`) and
  by every generated post page (`scripts/reading_theme.py`). Skips same-origin
  links, `mailto:`/`tel:`, and it does nothing at all when Do Not Track or
  Global Privacy Control is set.
- `src/index.js` — the worker. Refuses non-POST, malformed, oversized,
  same-origin, and non-http(s) payloads, then inserts one row.
- `schema.sql` — the `clicks` table.
- `../../scripts/outbound-report.mjs` — read-only report, grouped by link.

## Deploy (once)

```bash
cd workers/outbound
npx wrangler login                     # browser OAuth, once per machine
npx wrangler d1 create outbound-clicks # prints database_id
# paste that id over REPLACE_WITH_D1_DATABASE_ID in wrangler.toml
npx wrangler d1 execute outbound-clicks --remote --file schema.sql
npx wrangler deploy
```

`wrangler deploy` creates the `shobyde.com/api/out*` route on the zone. Workers
routes take precedence over Pages for the matching path, so the rest of the site
stays static.

## Check it works

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://shobyde.com/api/out          # 200, JSON hint
curl -s -X POST https://shobyde.com/api/out \
  -H 'content-type: text/plain' \
  -d '{"l":"https://example.com/smoke","p":"/smoke/"}'                        # 204
cd workers/outbound && npx wrangler d1 execute outbound-clicks --remote \
  --command "SELECT link, ts FROM clicks ORDER BY id DESC LIMIT 3;"           # the smoke row
```

Then open a post on the live site, click a source link, and re-run the last
query with the real URL.

## Report

```bash
node scripts/outbound-report.mjs --days 7      # top links by clicks
```

## Tests

```bash
node workers/outbound/test.mjs   # or: npm run test:outbound
```

The test stubs D1, so it runs offline: accepted click inserts exactly one row,
and every rejection path writes nothing.
