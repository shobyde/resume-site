# SpannerCG's Token Saving Is the Query, Not the Database
Tag: tools
Subtitle: SpannerCG's 50% token claim is really about graph queries replacing grep, a saving its local SQLite ancestor claims is even larger.
---
Google published SpannerCG this week and attached a number to it: up to 50% fewer tokens and 65% fewer tool calls for coding agents, from internal A/B tests on open-source repositories. The post does not name the repositories, the models, or the raw counts, so I read 50% as a ceiling rather than a result I could reproduce.

The mechanism is retrieval. An agent that greps and reads whole files spends tokens finding code before it can change it; Google puts that at 40% to 60% of turns. A code graph answers where something is defined, who calls it, and what breaks, in one query. Cutting the reads cuts the tokens, and because sessions are stateful, cuts them again on every later turn that would have re-sent those files. None of that needs Spanner.

The README confirms it: SpannerCG is derived from Colby Mchenry's CodeGraph, which stores its graph in a local SQLite file and carries 80.5k stars. Google's post never mentions the ancestor. CodeGraph's own README claims 62% fewer tokens and 88% fewer tool calls across seven repositories. That is a self-reported number too, on different repos and a different harness, so I can't call it the better result. It is a data point against the idea that the database is doing the work. The part worth adopting is a query interface you can point at a graph, whether that graph lives in SQLite or Spanner.

The trade-off the headline leaves out is resident context. CodeGraph's README says a session ends with about 80% more retrieval context still in the window. A graph query returns a larger, more structured slice than a grep hit. You make fewer calls but hold more context, and held context is what gets re-billed each turn. Whether SpannerCG inherits that cost is unanswered. I would measure tokens resident at the end of a task, not just tokens spent finding code, before trusting the saving to survive a long session.

Sources: [Google Cloud blog](https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner) · [SpannerCG coverage and fork details](https://theterminal.space/software/spannercg-google-code-graph-token-claim-codegraph-fork)
