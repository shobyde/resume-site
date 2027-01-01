# Canvas-Pulse Gives Agent-Built UIs a Feedback Loop
Tag: ui-direction
Subtitle: Canvas-Pulse turns browser checks into structured feedback an agent can use while it builds a UI.
---
The useful part of [Canvas-Pulse](https://github.com/gurneev-singh/canvas-pulse-mcp) is not that it gives an agent another screenshot. It gives the agent a repeatable way to ask whether its last change survived contact with a browser.

Its four MCP tools cover a sensible loop: inspect the page, profile frames, interact and capture newly triggered errors, then take a pruned DOM snapshot with accessibility and bounding-box data. The repository's demo makes the distinction concrete. A deliberately broken Canvas game has an overflow, a periodic frame stall, and a click-triggered exception. The tool reports each through a different signal instead of forcing the model to infer everything from pixels.

That matters for the kind of frontend work I do in agent-facing interfaces. A screenshot can show that a panel looks plausible. It cannot reliably tell the agent that the panel is 440 pixels outside the viewport, that a click introduced a new exception, or that a render loop has a 20 FPS 1% low. Those are assertions about behavior and geometry, so they should arrive as data the next turn can act on.

I would still keep this outside the agent's authority. A tool that says “zero errors” has verified the checks it knows how to run, not that the interface is correct. The agent can use the result to choose its next edit. A human or a test suite still needs to decide whether the interaction is acceptable, especially for accessibility and visual hierarchy.

The interesting design choice is the small tool surface. Four focused operations are easier to describe, invoke, and audit than a pile of browser primitives. I would want one more result field before using this in a serious loop: a stable evidence identifier tied to the URL, viewport, action sequence, and measurement window. Without that, an agent can fix a failure while quietly changing the conditions that produced it.

[Canvas-Pulse on Hacker News](https://news.ycombinator.com/item?id=51117685) is a small project, but the feedback pattern is larger than Canvas. Agent-built interfaces need machine-readable checks that sit between “the code compiled” and “the product works.”
