# A Widget's CSP Is an Integration Contract
Tag: ui-direction
Subtitle: CopilotKit's MCP Apps sandbox makes widgets declare their network origins in a CSP, turning a browser policy into an integration contract.
---
In November I wrote that MCP Apps and A2UI make opposite bets: the iframe gives the server freedom at the cost of host fidelity, while the native catalog keeps the surface trustworthy but limits what an agent can ask for. CopilotKit's v1.93.0 release narrows that gap on the iframe side. If an MCP widget calls `fetch`, opens a WebSocket, or embeds a nested frame, the server has to list those origins in `_meta.ui.csp` under `connectDomains`, `frameDomains`, or `resourceDomains`. Without an entry, the browser blocks the request. Native form submissions have to become bridge tool calls, and external links go through `ui/open-link`.

A sandboxed widget whose network reach is declared as data is easier for a host to reason about than one that can phone anywhere. The cost lands on the MCP server author. A widget that worked on localhost can fail in production on a missing `connectDomains` entry, and the failure shows up as blocked requests in the user's browser rather than as a build error. The same release notes say inline styles and scripts still work and scripts can still load from `localhost` on any port, so the policy tightens remote origins while leaving a local escape hatch.

I would rather see those declared origins checked when a host connects to the MCP server, before the widget renders, than discover them through a runtime block. A CSP is a good boundary. Making its allowlist legible ahead of time is the part that still feels unfinished.

Sources: https://github.com/CopilotKit/CopilotKit/releases and https://dalao.ai/p/copilotkit
