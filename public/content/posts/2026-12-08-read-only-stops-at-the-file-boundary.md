# Read-Only Stops at the File Boundary
Tag: dev
Subtitle: OpenAI's mcpfs mounts MCP servers over FUSE: tool schemas become readable files, while every call still leaves the mount with the backend's credentials.
---
[OpenAI's mcpfs](https://github.com/openai/mcpfs) mounts a server over FUSE or virtio-fs. Resources become files, skills become directories holding a `SKILL.md`, and every tool becomes a Bash script with its name, description and JSON schema in the comments above it. `tools/do_stuff --help` prints that contract, and reading the script never invokes the tool.

![Inside a dashed mount boundary, the read-only tree holds resources, a skill, and a tool script whose schema sits in comments above the executable logic. An arrow labelled EXEC leaves the tools line, crosses the boundary, and reaches the backend, where the daemon sends one MCP request per invocation and a process that can run the tool acts with the backend's credentials.](/content/posts/assets/2026-12-08-read-only-stops-at-the-file-boundary/read-only-tree-executable-tools.svg)

Read-only covers the tree and the cached bytes. Each invocation sends its own MCP request, and the README says what follows: a process that can execute the mounted tools acts with the backend's MCP credentials. Cancellation is not rollback either. mcpfs gives up on a call after five seconds without a response, and a timed-out tool may already have changed remote state. Skills are the counterexample in the same directory: every skill file is ordinary, non-executable data.

Prompts, sampling and interactive elicitation have no filesystem mapping. Elicitation is the one I would miss: it is where a server asks the user something in the middle of a tool call. The mount lets a server act and describe itself, and leaves it no way to talk.

I have been building the same bridge from the other end. boaz serves the tools subset of MCP over JSON-RPC, with the manifest's schema as each tool's `inputSchema` and validation on the server side. The rule I wrote into that code: a server that runs an undeclared argument teaches the caller that the schema is decorative. mcpfs puts that discipline in a better spot, with the schema in the file next to the code, so `cat` shows contract and implementation together.

Two limits from the README. Discovery processes every server's catalog at mount time, so one slow server delays startup for all of them. And the merged view is lossy: two servers offering `search` get `tools/docs:search` and `tools/local:search`, but resources on the same path collide.

OpenAI ships it as a developer demo and says so. A contract you can read before you call it, with the boundary drawn where the credentials are.

Sources: https://github.com/openai/mcpfs
