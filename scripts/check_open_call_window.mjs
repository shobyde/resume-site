// Probe 2: where exactly does the engine look for a tool result?
//
// The engine reads results out of the TRANSCRIPT, and only the ones that
// follow the last message the visitor sent. That scoping is what decides
// whether a late result can still land.
//
// This script pins the boundary down: it puts a result before a visitor
// message, after it, and asks whether each one is visible.
import fs from 'node:fs';
import { createRulesEngine } from '@shobyde/boaz/rules';
import { createAssistantKnowledge } from '../src/agent/knowledge.js';
import { DATA } from '../src/data.js';

const posts = JSON.parse(fs.readFileSync(new URL('../content/posts/index.json', import.meta.url), 'utf8'));
const postList = Array.isArray(posts) ? posts : posts.posts ?? [];
const manifest = JSON.parse(fs.readFileSync(new URL('../dist/agent-manifest.json', import.meta.url), 'utf8'));
const { knowledge, answers } = createAssistantKnowledge({ posts: postList });

const PAGE =
  'Contact. Email inquiry@shobyde.com or find him at https://www.linkedin.com/in/sho-byde-556954138/. ' +
  DATA.projects.map((project) => project.summary).join(' ');

const projectsList = async () => ({
  projects: DATA.projects.map((project) => ({
    title: project.title,
    summary: project.summary,
    stack: project.stack,
    details: Boolean(project.details),
  })),
});

const engine = createRulesEngine({
  knowledge,
  answers,
  capabilities: manifest.capabilities,
  grounding: { read: () => PAGE },
  constants: [...new Set(DATA.projects.flatMap((project) => project.stack))],
  callTool: async (id) => (id === 'projects.list' ? projectsList() : { note: `no handler for ${id}` }),
});

const text = (r) => String(r?.text ?? '').trim();
const observed = (id, value) => ({
  role: 'user',
  content: `[boaz] Query "${id}" returned ${JSON.stringify(value)}`,
});
const STACK = 'what stack does Hobnob use';
const report = [];
const check = (label, got, want) => report.push({ label, got, want, ok: got === want });

// A: result BEFORE the visitor's message. Invisible.
let messages = [
  observed('projects.list', await projectsList()),
  { role: 'user', content: STACK },
];
let result = await engine.complete({ messages });
const before = text(result);
console.log('result before the visitor message ->', JSON.stringify(before.slice(0, 60)));
check('a result before the visitor message is invisible', /Whisper/i.test(before), false);
check('a result before the visitor message leaves the call planned', /"tool"/.test(before), true);

// B: result AFTER the visitor's message. Visible.
messages = [
  { role: 'user', content: STACK },
  observed('projects.list', await projectsList()),
];
result = await engine.complete({ messages });
const after = text(result);
console.log('result after the visitor message  ->', JSON.stringify(after.slice(0, 60)));
check('a result after the visitor message is visible', /Whisper/i.test(after), true);

// C: the result lands after the visitor has sent a SECOND message that routes
// to the SAME rule. The visitor's second message resets the window, so the
// first result falls out of it, and only the result inside the new window is
// read.
messages = [
  { role: 'user', content: STACK },
  observed('projects.list', await projectsList()),
  { role: 'user', content: 'what stack does Readback use' },
  observed('projects.list', { projects: [{ title: 'Readback: a reading tracker', summary: 'x', stack: ['SQLite'] }] }),
];
result = await engine.complete({ messages });
const windowed = text(result);
console.log('result after a second message       ->', JSON.stringify(windowed.slice(0, 60)));
check('the first result falls out of the window', /Whisper/i.test(windowed), false);
check('the result inside the window is the one that is read', /SQLite/i.test(windowed), true);

// D: the window is keyed by capability id, so a second result for the SAME
// capability replaces the first rather than joining it.
messages = [
  { role: 'user', content: STACK },
  observed('projects.list', await projectsList()),
  observed('projects.list', { projects: [{ title: 'Hobnob: private meeting notes, no cloud', summary: 'x', stack: ['SQLite'] }] }),
];
result = await engine.complete({ messages });
const replaced = text(result);
console.log('two results, one capability         ->', JSON.stringify(replaced.slice(0, 60)));
check('the first result is replaced, not merged', /Whisper/i.test(replaced), false);
check('the last result for the capability is the one that counts', /SQLite/i.test(replaced), true);

console.log('');
for (const row of report) {
  console.log(row.ok ? 'PASS' : 'FAIL', row.label, '=>', JSON.stringify(row.got), row.ok ? '' : `(wanted ${JSON.stringify(row.want)})`);
}
console.log('');
console.log(`${report.filter((r) => r.ok).length}/${report.length} checks passed`);
process.exit(report.every((row) => row.ok) ? 0 : 1);
