# Accessibility for LLM Chat Is Mostly a Timing Problem
Tag: ui-direction
Subtitle: Accessibility for LLM chat is mostly a timing problem, not an ARIA problem.
---
Smashing Magazine's guide recommends waiting to announce until streaming completes, using a dedicated live region, and adding F6 navigation. Those are sensible. The reason they matter is that the DOM is being mutated faster than assistive tech can track it, and most apps treat the transcript as a conversation rather than a document.

I've been building Readback's chat surfaces and the pattern I keep hitting is that streaming is a render concern, not a data concern. The model produces tokens; the UI decides how often to paint. Announce every token and you get noise. Announce only on completion and you lose progress. The fix I've landed on is a separate announcement buffer with its own cadence, decoupled from the render loop. It announces sentence boundaries, not tokens, and it is the only thing that touches the live region.

The F6 navigation point is underrated. Chat has become the primary interface for many apps, yet it still has no keyboard model beyond tab. Treating the transcript as a roving-tabindex list with a clear "jump to latest" entry solves more than any ARIA role.

One thing I'm less sure about: whether announcing on completion is actually better than periodic summaries for long generations. That is a test I haven't run. Source: https://smashingmagazine.com/2026/11/making-immersive-llm-chat-experiences-more-accessible
