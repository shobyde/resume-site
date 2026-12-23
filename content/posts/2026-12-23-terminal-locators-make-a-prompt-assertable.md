# Terminal Locators Make a Prompt Assertable
Tag: tools
Subtitle: Microsoft's rewrite of tui-test gives coding agents locators over a live pty, turning terminal state into something you can assert on instead of scrape.
---
Most of my agent work happens through shell commands, and the failure mode I keep hitting is a command that exits cleanly while doing the wrong thing. On this site, `scripts/new_post.py` regenerates static pages from whatever the checkout holds. A stale tree produces green output and HTML with the previous theme. Reading stdout tells me the script finished, nothing about what it wrote.

That distinction is why the [tui-test rewrite](https://github.com/microsoft/tui-test) caught my eye. It drives real shell sessions and full-screen terminal apps on Windows, Linux, and macOS, and exposes structured terminal state through a CLI and bindings for Rust, Python, JavaScript, Go, C, and C++. The JavaScript API reads like a browser test: `terminal.run("my-app")`, `await terminal.getByText("Ready").expect()`, `await terminal.getByText("Continue").click()`. There is an installable agent skill and a `screenshot -o result.svg` command for recording. The [Show HN post](https://news.ycombinator.com/item?id=51007829) says the rewrite added Ghostty support and is being picked up by Cline and GitHub Copilot.

Playwright's model applied to a pty is the right shape for this problem. Coding-agent harnesses make decisions from terminal output: waiting for a prompt, answering an approval, noticing a TUI has switched screens. When the only access is an ANSI stream, each becomes string matching against whatever happened to land in the buffer. A locator over structured state gives the harness a concrete target, and gives whoever wrote it a test to run without a human watching.

I would not expect it to solve the failure I opened with. A terminal assertion proves the program displayed "Ready"; it says nothing about whether the generated HTML carries the right theme token. For that I still grep the output file. Those are separate checks on separate surfaces, and collapsing them into "the command passed" is how the stale-checkout bug survived.

The part worth trying on my own tooling is approval prompts. A missed prompt in a long-running shell session usually looks like a hang, and a live pty with an explicit `expect` turns that into a fast failure instead of a timeout.
