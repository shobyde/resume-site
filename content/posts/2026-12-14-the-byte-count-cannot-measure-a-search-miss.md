# The Byte Count Cannot Measure a Search Miss
Tag: tools
Subtitle: Context-mode makes context a retrieval problem, and a 99% byte saving cannot tell you when the one line that mattered was never retrieved.
---
context-mode went trending this week with a clean pitch: tool output never enters the agent's context window. It runs the tool in a sandbox, writes the full result to a per-project SQLite FTS5 index under `~/.context-mode`, and returns only what the agent asks for through `ctx_search`. The numbers are hard to argue with: a median reply 99.4% smaller on bench rows with 10 KB or more of raw output, and a 200K-window session that fell from $4.86 to $3.04 with no compactions.

The shape of it interests me more than the byte count. That index is a retrieval engine, with BM25, trigram matching and reciprocal rank fusion. I built something with the same skeleton in boaz, a model-free assistant for my own site. It ranks capabilities with BM25 over a manifest. The ranking formula was the easy part. The failures that cost me time produced no error.

With 22 capabilities, the word "he" inflated IDF enough to route "where is he based" to the wrong capability. Two capabilities sharing a noun suppressed answers unless the top score cleared an absolute floor and a 1.25x margin over second place. I fixed those by treating pronouns as stopwords and by deciding first whether the query was a question or a request. Each bug looked like the index had nothing to say. A miss and an empty result return the same thing.

The risk I would watch does not show up on a token bill. If `ctx_search` misses the one line that mattered, the agent continues with nothing, and it does so confidently. The benchmark measures what stayed out of context. It cannot measure what should have come back and didn't.

Code Mode is the more interesting half of the design. The agent writes a short script and only its printed output reaches the context, moving filtering out of ranking and into exact computation. It also assumes the agent can write the right filter before seeing the data. I would want recall numbers on that path before treating a 99% saving as a quality result.

Source: https://github.com/mksglu/context-mode
