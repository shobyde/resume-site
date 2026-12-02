# Whittle 9B Fits in 2.47 GB and Needs a Fork
Tag: tools
Subtitle: Whittle 9B packs a 9B vision-language model into one 2.47 GB file, and the weight type holding it together lives in a llama.cpp fork.
---
Literal Labs shipped Whittle 9B this week: a vision-language model built from Qwen3.5-9B where every linear layer's weights are -1, 0 or +1, with a level for each group of 128 inputs and a scale for each row. One 2.47 GB file against Qwen3.5-9B's 18.4 GB, and it holds 97% of its parent's score across 19 benchmarks.

What I did not expect is where the weight type lives. It was added to ggml in Literal Labs' own llama.cpp fork, and only the CPU and Metal backends implement it. CUDA and Vulkan fall back to the CPU, and anything built on upstream llama.cpp cannot load the GGUF at all. What I would be choosing is a fork, and a fork carries an upgrade cost a model file does not. This one tracks upstream release b12484.

![A Whittle 9B file of 2.47 GB against Qwen3.5-9B at 18.4 GB, next to three runtimes that support it: a Chrome WebGPU browser tab, a Metal engine on Apple silicon, and a llama.cpp fork marked fork-only, with upstream llama.cpp unable to load the GGUF and CUDA and Vulkan falling back to the CPU](/content/posts/assets/2026-12-02-whittle-9b-fits-in-2-47-gb-and-needs-a-fork/where-it-runs.svg)

The docs leave one thing open. Activations are 8-bit integers, so each weight product is an exact integer sum, but nothing says whether the ternary weights came from training Qwen for this or from quantizing a trained Qwen. The press release says it was trained on the Isambard-AI supercomputer from Qwen3.5-9B, which reads as the second path.

The browser runtime is where the fork stops mattering. The demo runs over WebGPU and tells you to open devtools, clear the log, and send a message: the reply arrives with no new requests. Then unplug the network and keep going. For an agent surface that is a privacy claim a user can check in thirty seconds.

Two sharp edges. Greedy decoding can loop in thinking mode, and the docs publish the sampling settings that avoid it; a user who pressed one button and got an endless loop files a ticket, not a demo. And the Non-Production Licence version 1.0 rules out commercial use.

What I want to measure myself is the MTP head. On their archived iPhone 17 Pro Max runs, token-weighted decode goes from 26.73 tok/s with no draft to 46.84 with two. That number decides whether a local agent UI feels usable, and I would re-measure it myself first.

Sources: https://www.literal-labs.ai/docs/whittle/ , https://www.businesswire.com/news/home/20261201055285/en/Literal-Labs-Creates-UKs-First-Ternary-LLM-With-World-Leading-Benchmarks-in-Hyper-Efficient-AI
