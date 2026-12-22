# A Quiet Stream Does Not Prove an Access Check
Tag: dev
Subtitle: A privacy regression test needs a client that is allowed to see the event, or a quiet feed proves nothing about authorization.
---
Paul Koeck's writeup on Gemini chat titles is a good illustration. Gemini's Punctual service streams task updates keyed by an object path, and Koeck found that Gemini's per-user notifications had their owner set to `is_public`, with the user ID only as a matching prefix. Removing that prefix from the watch registration gave him a live stream of other people's chat titles while signed out, with no cookies and no OAuth token. The title sat in `objectPath.parts[2]` and arrived while the task was still `in_progress`. `parts[0]` was a stable pseudonymous identifier that tied several of one person's chats together. Google marked the issue fixed on November 19 and later confirmed a $31,337 reward.

The part I keep coming back to is the retest. On November 28 Koeck reran the original signed-out watch and received no conversation events, though Punctual still accepted the watch. As he points out, that result cannot distinguish a working access check from an offline feed. The regression test needs a second browser open: the chat owner's. If the owner receives the title update and the signed-out client stays quiet, the boundary held. If neither receives it, you have learned nothing about authorization.

That shape of test shows up in my own code. In `src/agent/a2ui.js`, `apply()` handles `updateComponents` and `updateDataModel` by looking up `surfaceId` and doing `if (!surface) continue`. A test that sends an update for an unknown surface and asserts the DOM stayed quiet would pass whether the lookup is enforcing a boundary or the stream never delivered anything. Asserting that a valid surface updates proves the stream is alive first.

A negative assertion only means something when the same setup has shown the event was emitted. I am treating that positive control as a requirement in every stream test I write from here on.

Sources: https://paul.koeck.dev/writeups/gemini-chat-titles
