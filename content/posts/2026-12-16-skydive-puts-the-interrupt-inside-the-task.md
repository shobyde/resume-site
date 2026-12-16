# Skydive Puts the Interrupt Inside the Task
Tag: ui-direction
Subtitle: OpenAI's Skydive replaces the screenshot loop with a live video feed, and that changes where a user can interrupt an agent.
---
Skydive is a computer-use mode in the ChatGPT Mac app that streams a continuous view of the desktop into the model, rather than making it request a screenshot, act, then request another. The company reports 17x faster response on its Default tier and 26x on Fastest, with OSWorld 2.1 tasks dropping from about eleven minutes to two. I would treat those as vendor measurements. The architectural change underneath them is what I find interesting.

The old loop has a natural grain: request a screenshot, receive it, decide, click, request another. A user's chance to step in sits between those turns. A continuous feed removes that boundary. OpenAI says Skydive yields to mouse movement, that two Esc presses or the start shortcut stop it, and that it pauses before sending a message or deleting files. Taken together, those describe an interruption protocol that stays live through the whole task. The help docs are candid about the messy edge: moving your mouse may only pause the agent, and once you stop, it can take the pointer back.

I hit a smaller version of this in Hobnob. The global record hotkey is registered in Electron's main process, while the microphone stream and recording state live in the renderer. The main process can only ring a bell; it cannot stop what it cannot see. Deciding which side owns that state, and what the interruption is allowed to do, took more thought than wiring the shortcut ever did.

Skydive's speed is the part everyone will quote. The part I want to copy is the interrupt: a continuous shared view of the screen, plus a clear answer to who holds the brake when a human reaches for it.

Sources: https://openai.com/index/meet-skydive/ and https://help.openai.com/articles/20001745
