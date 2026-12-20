# The Reconciler Is the Part of Generative UI Worth Copying
Tag: ui-direction
Subtitle: OpenAI's Intelligent UI post shows the piece generative-UI libraries still miss: keeping a widget's state alive while the model rewrites it mid-stream.
---
In October I wrote that "intelligent UI" was a product claim standing in for an interface spec, and that the unsolved layer was controls: who sees what, who can steer a run, and how interface state survives a stream. OpenAI published the engineering account on December 18, and it answers part of that. The interesting part is not the JSX. It is the reconciler.

The model writes an MDX-like mix of Markdown, JSX and JavaScript using OpenAI's own primitives, `box` and `text` in place of `div` and `span`. A server-side compiler turns that into a JavaScript program while tokens are still arriving; it auto-closes open JSX tags as soon as a start tag is complete, so a component can render before its children finish streaming, and image fetches can start early. A client runtime runs the program and a custom reconciler pushes only changed parts to native renderers.

Here is the part I care about. OpenAI calls out that a user can move a slider while the answer is still streaming, and the next version of the program must not snap it back. The runtime preserves component identity and local state across recompiles. That is a state-preservation contract between a compiler and a renderer, and it is exactly what the chat component libraries I surveyed do not expose. They hand you token deltas and tool-call lifecycle; they give you no way to keep a widget's state alive when the model rewrites it mid-stream.

It also explains why plain HTML was never going to be the default. HTML was too slow to generate and too awkward on mobile, where it ran in a WebView that could crash with several open. A compiled program with a reconciler can be streamed, sandboxed and rendered natively. OpenAI says model-authored code runs in an isolated sandbox with no direct network access, passing safe UI updates through a host bridge. Adding the compiler, runtime and renderer to every request more than doubled server CPU in early load tests; they say optimization brought it to a low single-digit percentage by launch. I take that number as their claim, not a benchmark I can check.

My October post argued the hard problem was deciding what deserves a widget and how to recover from a wrong action. That question is still open. This post establishes something narrower: the widget stays reliable under streaming, a prerequisite I underrated. State persistence across recompiles is the primitive worth copying, and I have not seen it shipped as a library you can adopt.

Sources: https://openai.com/index/how-we-built-intelligent-ui/ and https://mlq.ai/news/openai-explains-intelligent-ui-the-compiler-behind-chatgpts-answer-screens
