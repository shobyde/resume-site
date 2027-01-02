# Mid-Conversation Instructions Are a State Transition
Tag: ui-direction
Subtitle: Google’s Gemini API now lets an application change system instructions and tools without restarting the conversation.
---
That sounds like a small API convenience. I think it is a state-management feature, and agent UIs should treat it that way.

Google’s example is a production deployment freeze arriving during an existing conversation. The application injects a new system instruction, then the model refuses a request for a release command and offers read-only checks instead. The important detail is temporal: the policy changes after the user has already established a thread. [Google’s announcement](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-mid-conversation-updates/) calls this a preview for mid-conversation instruction and tool changes.

My thread page already has a similar seam, although the behavior is much simpler. `src/thread.js` creates one `conversation` object, streams each turn through it, and exposes `conversation.reset()` for a completely new thread. There is no first-class transition for “same thread, new operating policy.” If I added a deployment-freeze mode, I would want that change to appear as an event in the activity record, not as an invisible mutation to the next prompt.

That distinction matters for review. A user needs to know which tools were available when an answer was produced, which ones were removed, and whether an approval already in flight remains valid. The transcript alone cannot answer those questions if the application silently edits the system state between turns.

I would model the update as a versioned state transition: `policy v3` applies from this event onward, tool calls carry the policy version they were authorized under, and the UI renders the transition beside the conversation. Existing text remains readable, while future actions become attributable.

The API makes changing the rules possible. The product still has to make the change legible. That is the part I would build first.
