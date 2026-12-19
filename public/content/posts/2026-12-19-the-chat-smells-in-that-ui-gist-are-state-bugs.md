# The Chat Smells in That UI Gist Are State Bugs
Tag: ui-direction
Subtitle: The LLM UI Smells gist is mostly taste advice, but its chat-specific points are state bugs, and my own thread renderer commits the worst one.
---
A gist called "LLM UI Smells" hit 1,141 points on Hacker News this week. Most of it is taste advice: kill the purple gradients, the emoji prefixes, the monospace eyebrows stamped above every card. That advice is fine. But the points that matter for a chat surface have nothing to do with taste. They're about state, and I say that as someone whose own renderer gets one of them wrong.

The worst smell in the dev.to writeup that grew out of the gist is auto-scroll that yanks the reader to the bottom mid-stream: `scrollTop = scrollHeight` on every token. I opened `src/thread.js` this morning and found exactly that in `appendAnswerText`. It sets the log to the bottom on every streamed chunk. Scroll up to reread a line while an answer is still arriving, and my code drags you back down.

The proposed fix is to pin only when the reader was already at the bottom, or to use CSS `overflow-anchor` with a single 1px anchor. The declarative version is appealing. But MDN, cited in the writeup, notes that a transform on the anchor node or any ancestor suppresses anchoring. My own `.agent__surface.is-streaming .a2ui-card` animates in with `translateY(4px)`. The CSS-only fix and my streaming animation are in direct conflict. The JS pinning approach survives the animation; the anchor does not.

What I'd add to the gist: these chat smells aren't taste problems, they're arguments about who controls the viewport. My bug lives in that fight, which is why a checklist about color never catches it.

Sources: https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb · https://dev.to/alanwest/ai-chat-ui-feels-cheap-10-llm-ui-smells-and-the-css-to-fix-them-1oi4
