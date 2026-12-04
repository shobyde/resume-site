const signupPath = '/api/circlosion/beta';
const maxBodyBytes = 2048;
const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function reply(message, status) {
  return Response.json({ message }, {
    status,
    headers: { 'Cache-Control': 'no-store' },
  });
}

async function signUp(request, db) {
  if (request.method !== 'POST') return reply('Use the beta signup form.', 405);
  if (request.headers.get('Origin') !== new URL(request.url).origin) {
    return reply('Submit your request from the Circlosion page.', 403);
  }
  const length = Number(request.headers.get('Content-Length'));
  if (!Number.isInteger(length) || length < 1 || length > maxBodyBytes) {
    return reply('Enter a valid email address.', 400);
  }
  if (!request.headers.get('Content-Type')?.startsWith('application/x-www-form-urlencoded')) {
    return reply('Submit your request from the Circlosion page.', 415);
  }

  const fields = new URLSearchParams(await request.text());
  const email = (fields.get('email') || '').trim().toLowerCase();
  // Which link brought them here. Not required, not trusted: reduced to a short
  // slug so it can never carry anything but a channel name.
  const source = (fields.get('src') || '').replace(/[^a-z0-9_-]/gi, '').slice(0, 40);
  if (email.length > 254 || !emailPattern.test(email)) {
    return reply('Enter a valid email address.', 400);
  }

  try {
    if (!fields.get('website')) {
      await db.prepare(`
          CREATE TABLE IF NOT EXISTS beta_signups (
            email TEXT PRIMARY KEY,
            requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            source TEXT
          )
      `).run();
      // Tables created before attribution existed still need the column; SQLite
      // has no IF NOT EXISTS for ADD COLUMN, so the failure is the normal case.
      try {
        await db.prepare('ALTER TABLE beta_signups ADD COLUMN source TEXT').run();
      } catch {}
      await db.prepare('INSERT INTO beta_signups (email, source) VALUES (?, ?) ON CONFLICT(email) DO NOTHING').bind(email, source || null).run();
    }
    return reply('You’re on the list. Watch for a beta invite by email.', 200);
  } catch {
    return reply('Signup is temporarily unavailable. Please try again later.', 503);
  }
}

export default {
  fetch(request, env) {
    if (new URL(request.url).pathname === signupPath) {
      return signUp(request, env.CIRCLOSION_BETA);
    }
    return env.ASSETS.fetch(request);
  },
};
