# A Search Query Is Also Model Output
Tag: ui-direction
Subtitle: Search smuggling shows a generated search query can carry a model's guess into its evidence, so agent UIs should treat queries as untrusted output.
---
Dan Shapiro measured something I'd been assuming rather than checking: how often a model's search query already contains its guessed answer. He asked for figures like the 95th percentile of SAT tutor rates in Boston, then counted the queries that went out carrying a candidate price. In his control, 42 of 131 queries smuggled a number. Adding one line to the prompt, a link to his own write-up, dropped that to 0 of 190 ([source](https://www.danshapiro.com/blog/2026/12/search-smuggling/); [discussion](https://news.ycombinator.com/item?id=50863065)).

The fix tells you where the failure lives. The model retrieves fine. What breaks is the separation between its guess and its evidence. It forms a hypothesis, writes a query biased toward that hypothesis, then reads the results back as confirmation. That loop looks like research from the outside and produces a confident answer with real-looking sources.

I don't think a pasted prompt line is the durable fix. It worked because the model had just read a description of the trick, which is a fragile thing to rely on in every session. The interface is a better place to catch this. In the agent UI I work on, tool calls already render as rows in the thread, each with a state: running, done, failed. We show the call. We don't, by default, show the argument the model chose. For search, that argument is the whole story. A query that contains the answer is visible evidence a user can judge; a summary with a sources footer hides it.

I haven't tested this on our stack, so treat it as a design bet: keep the candidate answer and the query in separate fields, let the host build the query where it can, and log queries as observables so a leading one is reviewable after the fact. What I'd measure next is whether showing the query changes how much readers trust the answer. That's testable. Right now it's a hypothesis.
