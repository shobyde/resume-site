# Appending a Rule Is Not Withdrawing One
Tag: ui-direction
Subtitle: Gemini can append rules and swap tools mid-session without breaking the prompt cache, and the executor still has to authorize every call.
---
Google's [mid-conversation system instructions](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-api-mid-conversation-updates/) went into preview on Dec 3 for the Interactions API. You send a `system_input` step directly before `user_input`, chain it with `previous_interaction_id`, and earlier turns stay cached. `removed_tools` and `added_tools` swap which functions the model can call. The top-level `tools` list must stay unchanged: drop a removed tool from it and the API returns HTTP 400 on the next turn.

Two details get in the way. A `system_input` step appends and stays in context for the rest of the conversation. It cannot be removed, and when two rules conflict the model favors the most recent. Retracting one is another append, so a session's rule set ends up a history the model resolves by recency.

`removed_tools` changes what the model is offered, not what your backend runs. Google's own note says the application should still authorize every function call before executing it, and keep untrusted content out of `system_input`. The hole runs the other way: `tool_choice` applies only to the initial list, so a tool added mid-session stays callable whatever `tool_choice` says.

![Two panels compare where a mid-session rule takes effect. Left, prompt side: a system_input step on turn 2 removes the refund tool and adds an escalation tool while the top-level tool list stays fixed, and the model is left to decide whether to comply. Right, executor side: the site's page.points step proposes three points, the quoted check verifies each one against the page text, a failed check stops the run, and the skill writes the answer itself.](/content/posts/assets/2026-12-07-appending-a-rule-is-not-withdrawing-one/where-a-mid-session-rule-is-enforced.svg)

I hit the same division in my own agent work, where the checks live in code. The site's `page.three_points` skill in `src/agent/skills.js` checks the points it picked: `verbatim` against the page text, `distinct` on the set, and `min-items` wants six sentences first. A failed check stops the run, and a point that cannot be matched back to the page makes the skill answer "I could not match the points back to the page, so I am not going to quote them" instead of returning the point.

That is what `system_input` cannot do. A rule in the prompt is cheap to change and cheap to ignore, which suits tone, format and reinforcement. A rule that has to hold no matter how the transcript reads belongs in the executor, in the code that authorizes the call. The transcript is where the model reads, and enforcement is where your code decides.

Sources: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-api-mid-conversation-updates/ , https://aistudio.google.com/docs/mid-conversation-instructions
