# A Call ID and a Capability ID Are Not the Same Key
Tag: ui-direction
Subtitle: Anthropic's async tools shipped this week, and every result they send carries the id of the call it belongs to.
---
A normal tool call gets one result and the conversation stops. An async call gets several: the first carries `status: "running"` and leaves the call open, later ones can be progress updates, and a final one ends it. Two calls to the same tool can be open at once, and the second result cannot overwrite the first.

![A call id and a capability id are not the same key. The left panel shows two calls, each with its own running, progress and final results. The right panel shows my engine's transcript, where one slot per tool means the last result wins and a late result falls out of the read window.](/content/posts/assets/2026-12-11-a-call-id-and-a-capability-id-are-not-the-same-key/call-id-vs-capability-id.svg)

My engine keys its results by capability id, one slot per tool, and the panel keys its call rows the same way. I wanted to know what that costs, so I drove the shipped engine with a running result and read the transcript.

A running result is read as data. The engine does not plan the call again and does not say the work is still running. It answers "I read that value." The status field changes nothing: a result marked running and the same result without the field produce identical answers. The fact adapter reads `result.projects` and cannot see the status, so a half-finished read looks final.

The second problem is the window. The engine reads results out of the transcript, but only the ones after the visitor's last message. A result that lands after the visitor has moved on is still in the transcript and no longer readable. Ask the original question again and the engine plans the tool a second time, because the outcome it already holds is behind the window.

Two calls to the same tool share one slot, so the second result replaces the first. The panel drops the second call row for the same reason. It knows three states for a call, running, done and failed, and none of them is "still running, with progress," because there is nowhere to put the progress.

None of this is broken today: every tool here answers in microseconds, and no visitor sends a second question mid-read. The protocol asks for a capability I do not have, and getting it wrong produces a wrong answer rather than an error.

Sources: https://platform.claude.com/docs/en/agents-and-tools/tool-use/async-tools , https://claude.com/changelog/async-tools-keep-claude-working
