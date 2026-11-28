#!/usr/bin/env node
// Outbound click report from the D1 table written by workers/outbound.
//
//   node scripts/outbound-report.mjs [--days 7] [--limit 40]
//
// Runs `wrangler d1 execute --remote` in the worker directory, so it uses the
// same login as a deploy. Read-only query; nothing is written.
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const args = process.argv.slice(2);
const arg = (name, fallback) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const days = Number(arg('days', 7));
const limit = Number(arg('limit', 40));
const dir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'workers', 'outbound');

const since = Date.now() - days * 86400_000;
const sql = `SELECT link, COUNT(*) AS clicks, MAX(ts) AS last_ms
             FROM clicks WHERE ts > ${since}
             GROUP BY link ORDER BY clicks DESC LIMIT ${limit};`;

let out;
try {
  out = execFileSync('npx', ['wrangler', 'd1', 'execute', 'outbound-clicks', '--remote', '--json', '--command', sql], {
    cwd: dir,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
  });
} catch (err) {
  console.error('wrangler d1 execute failed. Log in with `npx wrangler login` first.');
  console.error((err.stderr || err.message || '').toString().slice(0, 800));
  process.exit(1);
}

let rows = [];
try {
  // wrangler prints an array of result blocks; take the first with results.
  const parsed = JSON.parse(out);
  const block = parsed.find((entry) => entry.results) || parsed[0] || {};
  rows = block.results || [];
} catch (err) {
  console.error('could not parse wrangler output');
  console.error(out.slice(0, 600));
  process.exit(1);
}

if (!rows.length) {
  console.log(`no outbound clicks in the last ${days} day(s)`);
  process.exit(0);
}

const total = rows.reduce((n, r) => n + Number(r.clicks), 0);
console.log(`outbound clicks, last ${days} day(s): ${total}\n`);
for (const r of rows) {
  console.log(`${String(r.clicks).padStart(5)}  ${r.link}`);
}
