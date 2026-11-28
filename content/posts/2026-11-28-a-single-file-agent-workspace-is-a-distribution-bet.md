# A Single-File Agent Workspace Is a Distribution Bet
Tag: ui-direction
Subtitle: Nemilia ships as one HTML file: drag-and-drop agent pipelines, MCP tools, client-side RAG, and WebGPU-hosted local models, with no backend and no build step.
---
That is a striking demo, but the interesting part is the distribution model. A single file you can save and reopen removes the entire install-and-configure surface that kills agent tools for casual users. The trade-off is that everything runs in the browser tab: state, the RAG index, and model weights all live in client storage, so the workspace is only as durable as the browser profile holding it. There is no server to back up, but there is also no server to recover from. I have hit this same wall with Readback's on-device storage: the demo is frictionless and the failure mode is silent data loss. What I would want to see before trusting it is an export and import path that is first-class, not a hidden menu item.

Source: https://news.ycombinator.com/item?id=47262556
