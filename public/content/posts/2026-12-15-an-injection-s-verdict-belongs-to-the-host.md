# An Injection's Verdict Belongs to the Host
Tag: dev
Subtitle: The same injected instruction can be benign or dangerous depending on runtime context, so string matching alone cannot decide what to block.
---
That framing stuck with me because I have been building an agent on a fixed set of rules, and "context" turns out to be a much smaller thing than the security write-ups imply. In the piece, the verdict depends on who built the agent, what it can reach and whether the action is normal for it. All three are facts about the host. The runtime records an agent, an action and a verdict, but not the identity, permissions, connectivity and activity that should explain the verdict.

The assistant on my own site is a good small example. It never sees a DOM dump and generates no code. A build step extracts every capability into a closed manifest, a question is ranked against that manifest, and either a declared rule answers it or a keyword engine calls one registered handler. Mutating actions pass a confirmation gate and a turn is capped at three calls. When a rule runs out of facts it says so instead of guessing. None of that is a model judging a string at runtime. It is host structure deciding in advance what the agent is even able to do.

So when I read that the same injection produces two outcomes, my first thought was that the two runtimes were different machines. Give one agent a mail API and confine the other to a project list, and the text stays identical while the risk changes completely. A blocklist cannot see that difference, because the difference lives outside the text.

I don't think this settles frontend trust design. Most chat UIs still ingest external content and have no manifest to constrain what a reply can trigger, so they do need runtime signals. But it does suggest where to spend the effort. Decide what an agent can touch before you argue about what to filter. On my site the answer was to shrink the surface until there was little left to inject into.

Source: https://thehackernews.com/expert-insights/2026/12/same-injection-two-outcomes-what-agent.html
Source: https://www.reco.ai/state-of-agent-security-2026-form
