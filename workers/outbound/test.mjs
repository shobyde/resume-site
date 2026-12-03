// Node test for the outbound click worker. No network, no Cloudflare account:
// the D1 binding is a stub that records what the worker would insert.
//
//   node workers/outbound/test.mjs
import assert from 'node:assert/strict';
import worker from './src/index.js';

function fakeEnv() {
  const rows = [];
  const statements = [];
  return {
    rows,
    statements,
    DB: {
      prepare(sql) {
        const stmt = { sql, values: null };
        statements.push(stmt);
        return {
          bind(...values) {
            stmt.values = values;
            return {
              async run() {
                rows.push({ sql, values });
                return { success: true };
              },
            };
          },
        };
      },
    },
  };
}

const post = (path, body) =>
  new Request(`https://shobyde.com${path}`, {
    method: 'POST',
    body: typeof body === 'string' ? body : JSON.stringify(body),
    headers: { 'user-agent': 'test-agent' },
  });

async function run() {
  // A real external click is recorded once with its destination host.
  let env = fakeEnv();
  let res = await worker.fetch(
    post('/api/out', { l: 'https://www.anthropic.com/research/migrating-api-to-rust', p: '/posts/x/', r: '' }),
    env,
    {}
  );
  assert.equal(res.status, 204);
  assert.equal(env.rows.length, 1);
  const [ts, link, host, page, referrer, ua] = env.rows[0].values;
  assert.equal(typeof ts, 'number');
  assert.equal(link, 'https://www.anthropic.com/research/migrating-api-to-rust');
  assert.equal(host, 'www.anthropic.com');
  assert.equal(page, '/posts/x/');
  assert.equal(referrer, '');
  assert.equal(ua, 'test-agent');

  // Same-origin, non-http schemes and junk bodies are refused, not logged.
  const rejected = [
    { l: 'https://shobyde.com/posts/y/' },
    { l: 'https://www.shobyde.com/x' },
    { l: 'mailto:inquiry@shobyde.com' },
    { l: 'javascript:alert(1)' },
    { l: 'not a url' },
    {},
  ];
  for (const body of rejected) {
    env = fakeEnv();
    res = await worker.fetch(post('/api/out', body), env, {});
    assert.equal(res.status, 400, `expected 400 for ${JSON.stringify(body)}`);
    assert.equal(env.rows.length, 0, `wrote a row for ${JSON.stringify(body)}`);
  }

  // Oversized bodies and malformed JSON fail closed.
  env = fakeEnv();
  res = await worker.fetch(post('/api/out', 'x'.repeat(2000)), env, {});
  assert.equal(res.status, 400);
  assert.equal(env.rows.length, 0);

  env = fakeEnv();
  res = await worker.fetch(post('/api/out', 'not json'), env, {});
  assert.equal(res.status, 400);
  assert.equal(env.rows.length, 0);

  // GET is a hint, not a log entry; other paths are 404.
  env = fakeEnv();
  res = await worker.fetch(new Request('https://shobyde.com/api/out'), env, {});
  assert.equal(res.status, 200);
  assert.equal(env.rows.length, 0);

  env = fakeEnv();
  res = await worker.fetch(post('/api/other', { l: 'https://example.com' }), env, {});
  assert.equal(res.status, 404);
  assert.equal(env.rows.length, 0);

  // Without the binding the worker still answers 204: a missing database must
  // not surface as an error in the page console.
  res = await worker.fetch(post('/api/out', { l: 'https://example.com/a' }), {}, {});
  assert.equal(res.status, 204);

  console.log('outbound worker: all assertions passed');
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
