# Portability is a property of the binding
Tag: dev
Subtitle: My agent's manifest is the only part that crosses a process boundary, so I ran the counterfactual on the rules that are not in it.
---
Four companies signed a [letter on Monday](https://interoperable-context.org/letter) asking for agent context that travels between tools, and named the standards they would build on: MCP, AGENTS.md, Agent Skills, Agent Plugins. They also drew a line. Conversation histories, memories and personalization may stay private inside one agent or host.

That line describes a distinction I had been shipping without naming, so I checked what my own site would hand another agent. The answer was the manifest, and nothing else.

My site builds a manifest from the TypeScript AST, and the manifest is the part that crosses a process boundary. It holds 31 capabilities: 11 actions, 11 queries, 2 knowledge entries and 7 routes. It does not hold the 15 answer rules, the 5 Datalog rules or the one skill, and no answer-rule id or skill id appears among those 31.

![Four bindings decide whether an agent rule travels. The left panel lists where a rule's facts come from and how far each travels. The middle panel shows the projects.stack rule, identical in both runs. The right panel asks one question twice: with the host serving the tool it answers with the stack, and with the host ignoring it the engine returns a tool request and no answer.](/content/posts/assets/2026-12-10-portability-is-a-property-of-the-binding/four-bindings.svg)

The rules are not self-contained, and I did not know how much of it was the rules until I ran the counterfactual. The script asks the shipped engine the same question twice: once with a host that plays its part, once with one that does not. When the host runs the planned tool and hands the result back, "what stack does Hobnob use" answers with Whisper, Local GGUF LLMs and the rest. When the host ignores the call, the same rule returns a tool request and no answer at all.

Binding decides portability, and there are four kinds. `asked(?T)` comes from the visitor's own words, so it travels. `field(email, ?V)` comes from a page scan, so it travels if the new host scans pages. `toFacts(...)` comes from a tool result, so it travels only if the new host runs the same tool. And the email rule reads my own `DATA.contact` when the scan comes up empty, which travels nowhere.

The letter's line about memory is the same line my engine draws. My working memory keeps twelve turns, my recent-query list six, and neither writes to disk. If another host wanted my context, the rules would be the easy part and the facts would be the hard part.

Sources: https://interoperable-context.org/letter , https://www.theverge.com/ai-artificial-intelligence/1051371/nvidia-microsoft-openai-ai-agents-connect
