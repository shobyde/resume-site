// Outbound link click collector for shobyde.com.
//
// The site is static on Cloudflare Pages, so there is no server to log a click
// into. This worker owns exactly one path, /api/out, and appends one row per
// external click to a D1 table. Nothing else is stored: no cookie, no visitor
// id, no IP address. The page sends a beacon after the click, so navigation is
// never delayed and a failure is invisible to readers.

const MAX_BODY = 1024;
const MAX_LEN = { l: 512, p: 200, r: 300 };

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json', 'cache-control': 'no-store' },
  });
}

function clean(value, limit) {
  return typeof value === 'string' ? value.slice(0, limit) : '';
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/+$/, '');

    if (path !== '/api/out') {
      return json({ ok: false, error: 'not_found' }, 404);
    }

    // The beacon is a POST; a GET means someone typed the URL or a crawler
    // followed it, and there is nothing to count.
    if (request.method !== 'POST') {
      return json({ ok: true, hint: 'external link click collector' });
    }

    const raw = await request.text();
    if (!raw || raw.length > MAX_BODY) {
      return json({ ok: false, error: 'bad_body' }, 400);
    }

    let payload;
    try {
      payload = JSON.parse(raw);
    } catch {
      return json({ ok: false, error: 'bad_json' }, 400);
    }

    let target;
    try {
      target = new URL(clean(payload.l, MAX_LEN.l));
    } catch {
      return json({ ok: false, error: 'bad_link' }, 400);
    }

    // Only clicks that actually leave the site count, and the request must not
    // be usable to write arbitrary strings into the table.
    if (target.protocol !== 'https:' && target.protocol !== 'http:') {
      return json({ ok: false, error: 'bad_scheme' }, 400);
    }
    if (target.hostname === url.hostname || target.hostname.endsWith('.shobyde.com')) {
      return json({ ok: false, error: 'internal' }, 400);
    }

    const row = {
      ts: Date.now(),
      link: target.href.slice(0, MAX_LEN.l),
      host: target.hostname.slice(0, 96),
      page: clean(payload.p, MAX_LEN.p),
      referrer: clean(payload.r, MAX_LEN.r),
      ua: clean(request.headers.get('user-agent'), 200),
    };

    // The visitor is already gone by now, so the write belongs in waitUntil:
    // respond first, then insert. Without the binding the endpoint stays quiet
    // rather than throwing into the page console.
    if (env && env.DB && typeof env.DB.prepare === 'function') {
      const write = env.DB.prepare(
        'INSERT INTO clicks (ts, link, host, page, referrer, ua) VALUES (?, ?, ?, ?, ?, ?)'
      )
        .bind(row.ts, row.link, row.host, row.page, row.referrer, row.ua)
        .run();
      if (ctx && typeof ctx.waitUntil === 'function') ctx.waitUntil(write);
      else await write;
    }

    return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
  },
};
