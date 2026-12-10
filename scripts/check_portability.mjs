// Counterfactual: how much of this site's agent context survives a change of
// host?
//
// Nothing here is a reimplementation. The script drives the shipped
// `createRulesEngine` from boaz with the site's real `createAssistantKnowledge`,
// the real manifest, and the same capability handlers the bench harness uses.
//
// The engine has three ways to get facts:
//
//   1. `asked(?T)`    -- the term the visitor typed, injected per turn.
//   2. `field(k, ?V)` -- a value the host's page scan found, injected per turn.
//   3. `toFacts(...)` -- facts a rule derives from a tool result the HOST ran.
//
// (3) is the expensive one. The engine plans the tool call and returns it; the
// host runs it and hands the result back as `observations` on the next turn.
// A rule that needs (3) therefore only answers on a host that runs the same
// tool and wires the result back.
//
// The script runs the same question twice: once with a host that plays its
// part, once with a host that does not, so the difference is evidence rather
// than an argument.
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

// The site's own handler for projects.list, the one the page really serves.
const projectsList = async () => ({
  projects: DATA.projects.map((project) => ({
    title: project.title,
    summary: project.summary,
    stack: project.stack,
    details: Boolean(project.details),
  })),
});

const makeEngine = ({ scan }) =>
  createRulesEngine({
    knowledge,
    answers,
    capabilities: manifest.capabilities,
    grounding: { read: () => (scan ? PAGE : '') },
    constants: [...new Set(DATA.projects.flatMap((project) => project.stack))],
    callTool: async (id) => (id === 'projects.list' ? projectsList() : { note: `no handler for ${id}` }),
  });

const text = (result) => String(result?.text ?? '').trim();

/**
 * The host's job, as the engine defines it: run the tool the engine planned
 * and hand the result back as `observations` on the next turn.
 *
 * `servesTools: false` is a host that ignores the plan. The engine then keeps
 * asking for a tool call it will never get, and the turn ends on the plan.
 */
async function runTurn(engine, query, { servesTools }) {
  let observations = {};
  let result = await engine.complete({
    messages: [{ role: 'user', content: query }],
    observations,
  });
  for (let round = 0; round < 3; round += 1) {
    const planned = text(result);
    if (!planned.includes('"tool"')) break; // the engine planned something else
    const id = planned.match(/"tool"\s*:\s*"([^"]+)"/)?.[1];
    if (!id) break;
    if (!servesTools) break; // the host never runs it
    observations = { [id]: await projectsList() };
    result = await engine.complete({
      messages: [{ role: 'user', content: query }],
      observations,
    });
  }
  return text(result);
}

const hostEngine = makeEngine({ scan: true });
const bareEngine = makeEngine({ scan: false });

const stackWith = await runTurn(hostEngine, 'what stack does Hobnob use', { servesTools: true });
const stackWithout = await runTurn(bareEngine, 'what stack does Hobnob use', { servesTools: false });
const emailWith = await runTurn(hostEngine, 'what is his email', { servesTools: true });
const emailWithout = await runTurn(bareEngine, 'what is his email', { servesTools: false });

// What the manifest carries.
const manifestIds = new Set(manifest.capabilities.map((capability) => capability.id));
const answerIds = answers.map((answer) => answer.id);
const skillSource = fs.readFileSync(new URL('../src/agent/skills.js', import.meta.url), 'utf8');
const skillId = (skillSource.match(/^  id: '([^']+)'/m) ?? [])[1];

const report = [];
const check = (label, got, want) => {
  const ok = got === want;
  report.push({ label, got, want, ok });
  return ok;
};

console.log('--- what stack does Hobnob use ---');
console.log('host runs the tool :', JSON.stringify(stackWith));
console.log('host ignores it    :', JSON.stringify(stackWithout));
console.log('--- what is his email ---');
console.log('host scans the page:', JSON.stringify(emailWith));
console.log('host scans nothing :', JSON.stringify(emailWithout));
console.log('--- what the manifest carries ---');
console.log('capabilities:', manifest.capabilities.length);
console.log('answer rules:', answerIds.length, '| present in manifest:', answerIds.filter((id) => manifestIds.has(id)).length);
console.log('skill:', skillId, '| present in manifest:', manifestIds.has(skillId));

check('stack join answers when the host serves the tool', /Whisper/i.test(stackWith), true);
check('stack join does not answer when the host ignores the tool', /Whisper/i.test(stackWithout), false);
// The email rule falls back to the site's own DATA.contact, so it answers from
// the host's data even with no page scan. That is a third kind of binding,
// and the least portable of the three: the value lives in the host's module.
check('email answers when the host scans the page', emailWith.toLowerCase().includes('inquiry@shobyde.com'), true);
check('email answers from the host module even with no scan', emailWithout.toLowerCase().includes('inquiry@shobyde.com'), true);
check('no answer rule id is in the manifest', answerIds.filter((id) => manifestIds.has(id)).length, 0);
check('the skill is not in the manifest', manifestIds.has(skillId), false);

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
process.exit(report.every((row) => row.ok) ? 0 : 1);
