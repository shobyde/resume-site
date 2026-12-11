// Probe: an open tool call, and what the engine's observation channel does
// with a result that is still running.
//
// Nothing here is a reimplementation. The script drives the shipped
// `createRulesEngine` from boaz with the site's real `createAssistantKnowledge`,
// the real manifest, and the same `projects.list` handler the panel uses.
//
// Anthropic's async tools (GA on the Messages API, Dec 9 2026) split one tool
// call into several results: the first result carries `status: "running"` and
// leaves the call open, a later result ends it. The protocol keys results to a
// CALL id, so two calls to the same capability can be in flight at once.
//
// This engine has one observation channel per turn, keyed by CAPABILITY id.
// The script asks what that channel does with a running result, with a result
// that arrives after the visitor has moved on, and with two calls to the same
// capability at once.
import fs from 'node:fs';
import { createRulesEngine } from '@shobyde/boaz/rules';
import { createAssistantKnowledge } from '../src/agent/knowledge.js';
import { DATA } from '../src/data.js';

const posts = JSON.parse(fs.readFileSync(new URL('../content/posts/index.json', import.meta.url), 'utf8'));
const postList = Array.isArray(posts) ? posts : posts.posts ?? [];
const manifest = JSON.parse(fs.readFileSync(new URL('../dist/agent-manifest.json', import.meta.url), 'utf8'));

const { knowledge, answers } = createAssistantKnowledge({ posts: postList });

// The page the panel would read; contact details live only in the DOM.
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

const text = (result) => String(result?.text ?? '').trim();
const planned = (value) => value.match(/"tool"\s*:\s*"([^"]+)"/)?.[1] ?? null;

// The transcript line the host writes when a tool has answered. The engine
// reads results back out of the transcript, so this is the channel under test.
const observed = (id, value) => ({
  role: 'user',
  content: `[boaz] Query "${id}" returned ${JSON.stringify(value)}`,
});

const STACK = 'what stack does Hobnob use';
const report = [];
const check = (label, got, want) => {
  const ok = got === want;
  report.push({ label, got, want, ok });
  return ok;
};

/* ------------------------------------------------------------------ */
console.log('--- a running result ---');

let messages = [{ role: 'user', content: STACK }];
let result = await engine.complete({ messages });
check('the engine plans projects.list first', planned(text(result)), 'projects.list');

// The host answers right away with a running result, the way Anthropic's
// protocol says to: the call is open, the work is not finished.
messages = [...messages, observed('projects.list', { status: 'running', job: 12 })];
result = await engine.complete({ messages });
const runningAnswer = text(result);
console.log('the engine answers:', JSON.stringify(runningAnswer));
check('the engine does not plan the call again', planned(runningAnswer), null);
check('the engine does not say the work is still running', /still running|running/i.test(runningAnswer), false);
check('the engine does not answer with the stack', /Whisper/i.test(runningAnswer), false);

/* ------------------------------------------------------------------ */
console.log('');
console.log('--- a result that arrives after the visitor moved on ---');

// The visitor asks something else before the work finishes.
messages = [...messages, { role: 'user', content: 'who is he' }];
result = await engine.complete({ messages });
check('the second question is answered', /engineering manager/i.test(text(result)), true);

// The outcome lands. The host appends it to the transcript.
messages = [...messages, observed('projects.list', await projectsList())];
result = await engine.complete({ messages });
const afterLate = text(result);
console.log('the engine answers:', JSON.stringify(afterLate.slice(0, 80)));
check('the late result does not answer the earlier question', /Whisper/i.test(afterLate), false);

// The visitor asks the original question again, with the outcome already in
// the transcript.
messages = [...messages, { role: 'user', content: STACK }];
result = await engine.complete({ messages });
const reasked = text(result);
console.log('re-asked, the engine answers:', JSON.stringify(reasked.slice(0, 80)));
check('the engine plans the call again even though the outcome is in the transcript', planned(reasked), 'projects.list');

/* ------------------------------------------------------------------ */
console.log('');
console.log('--- a running result that carries the payload ---');

// The sharpest case. The host answers with a running result that ALSO carries
// the payload the fact adapter expects. The adapter reads `result.projects`
// and has no way to see the status, so a half-finished read looks final.
const payload = (await projectsList()).projects;
const runningWithPayload = { status: 'running', job: 12, projects: payload };
let marked = [{ role: 'user', content: STACK }];
marked = [...marked, observed('projects.list', runningWithPayload)];
result = await engine.complete({ messages: marked });
const markedAnswer = text(result);
console.log('the engine answers:', JSON.stringify(markedAnswer.slice(0, 90)));
check('a running result with a payload is read as final', /Whisper/i.test(markedAnswer), true);
check('the engine never says the work is still running', /running/i.test(markedAnswer), false);

// The same payload with no status field. If the answers are identical, the
// status field carries no weight at all: the engine cannot tell the two apart.
let plain = [{ role: 'user', content: STACK }];
plain = [...plain, observed('projects.list', { projects: payload })];
result = await engine.complete({ messages: plain });
const plainAnswer = text(result);
console.log('without the status field:', JSON.stringify(plainAnswer.slice(0, 90)));
check('the status field changes nothing', markedAnswer === plainAnswer, true);

/* ------------------------------------------------------------------ */
console.log('');
console.log('--- two calls to the same capability ---');

const second = { projects: [{ title: 'Hobnob: private meeting notes, no cloud', summary: 'x', stack: ['SQLite'] }] };
let both = [{ role: 'user', content: STACK }];
both = [...both, observed('projects.list', await projectsList())];
both = [...both, observed('projects.list', second)];
result = await engine.complete({ messages: both });
const twoCalls = text(result);
console.log('the engine answers:', JSON.stringify(twoCalls));
check('the first result is still readable', /Whisper/i.test(twoCalls), false);
check('the second result wins', /SQLite/i.test(twoCalls), true);

/* ------------------------------------------------------------------ */
console.log('');
console.log('--- the panel has three states for a call ---');

// The thread panel renders a call in one of three states, and it keys them by
// capability id too. Read the source rather than restate it: the pending state
// is written into the row when the call starts, and the finished states are
// written when it resolves.
const thread = fs.readFileSync(new URL('../src/thread.js', import.meta.url), 'utf8');
const pending = thread.match(/thread-call__state">([a-z]+)</)?.[1] ?? null;
const finished = thread.match(/state\.textContent = ok \? '([a-z]+)' : '([a-z]+)'/);
const allStates = [pending, ...(finished ? finished.slice(1) : [])].filter(Boolean);
console.log('the states in src/thread.js:', allStates.join(', '));
check('the panel knows three states', allStates.length, 3);
check('the pending state is called running', pending, 'running');
check('the panel has a failed state', allStates.includes('failed'), true);

// The panel never sets a state between pending and finished: there is no
// "still running" and no "still running, with progress". The pending state is
// written into the row when the row is built; the finished state is written
// onto that row when the call resolves.
const created = thread.match(/<span class="thread-call__state">([a-z]+)</);
const setters = [...thread.matchAll(/state\.textContent = ([^;]+);/g)].map((m) => m[1].trim());
console.log('the pending state is written at build time:', created?.[1]);
console.log('every later write to a call state:', setters.join(' | '));
check('the pending state is written when the row is built', created?.[1], 'running');
check('the call state is written exactly once after that', setters.length, 1);

// A second call to the same capability: the panel drops the row.
const keyedById = /turn\.calls\.set\(id, call\)/.test(thread) && /turn\.calls\.has\(id\)/.test(thread);
check('the panel keys its call rows by capability id', keyedById, true);

/* ------------------------------------------------------------------ */
console.log('');
console.log('--- checks ---');
for (const row of report) {
  console.log(
    row.ok ? 'PASS' : 'FAIL',
    row.label,
    '=>',
    JSON.stringify(row.got),
    row.ok ? '' : `(wanted ${JSON.stringify(row.want)})`,
  );
}
console.log('');
console.log(`${report.filter((row) => row.ok).length}/${report.length} checks passed`);
process.exit(report.every((row) => row.ok) ? 0 : 1);
