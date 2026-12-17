# The Display Decides the Interrupt
Tag: ui-direction
Subtitle: Google's background computer use runs in a virtual display, which changes the interruption contract from Skydive's shared-screen model.
---
Google shipped background computer use in the Gemini Mac app on December 15, one day after OpenAI's Skydive. The two land on opposite interaction contracts, and the difference comes down to which display the agent works on.

Skydive streams a continuous view of my desktop into the model. I watch it drive my screen, and my chance to interrupt lives inside that shared view. Gemini's version runs in its own virtual display. Google's release notes say the screen and cursor stay free, work spans local files, desktop apps and the web, and I choose which apps it can access, watch live, stop in one click, and confirm sensitive actions. It is rolling out free in English to adult personal accounts in the US, India, Japan and Korea.

The display choice decides the interruption contract. On a shared screen, the human reaches for the mouse to brake, and the hard part is arbitrating who holds the pointer when both want it. On a separate display, there is no pointer fight, so the brake becomes a kill switch plus confirmation gates on risky steps. That is a cleaner contract, but it moves the burden onto the approval prompts. An agent you cannot see is only safe if "stop" and "confirm" are trustworthy.

I know the second problem well. In Hobnob, the global record hotkey lives in Electron's main process while recording state lives in the renderer. The main process can only ring a bell; it cannot stop what it cannot see. Background agents have the same shape: a thin, always-available brake on the outside, and real authority on the inside. I would copy Google's isolation, then spend the time on the kill switch and the confirmation gates.

Sources: https://gemini.google/release-notes/ and https://openai.com/index/meet-skydive/
