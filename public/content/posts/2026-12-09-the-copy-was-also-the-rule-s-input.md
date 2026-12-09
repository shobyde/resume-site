# The Copy Was Also the Rule's Input
Tag: dev
Subtitle: A rulebook for LLM slop landed this week, and running it against my own site turned up a disclosure that was load-bearing.
---
The gist [names eight smells](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb), from monospace eyebrows to purple gradients. One is context leakage: the UI narrating its own implementation. That is the smell I carry.

So I audited my own site against the list. Zero violet hexes, zero emoji, zero marketing verbs in visitor-facing copy but one in a résumé bullet. I was doing fine, and said so, which is what I would flag in someone else's review.

Then I counted the disclosure. Eighteen times across four surfaces, my site tells the visitor how it is built: "no model", "model-free · 0 kB", "no model server". What happens when I take the words out is the interesting part.

![A card whose subtitle ends "an in-browser assistant with no model" feeding a rule that tests the card copy for one of seven words, six promises and one implementation detail, and the output panel showing the answer it produces with the disclosure present and the empty string it produces without it.](/content/posts/assets/2026-12-09-the-copy-was-also-the-rule-s-input/rule-reads-the-card.svg)

My site assistant has a rule for "does Boaz send my data to a server". It reads the card and tests the copy against seven words: no cloud, local, offline, on-device, private, nothing leaving, no model. Six are promises to the user. The seventh describes the implementation.

I ran the shipped rule against four card versions. As it ships, it answers. Drop "with no model" from the title and it still answers, because the summary carries it. Rewrite that sentence as "Your data stays on your machine" and the rule returns an empty string, so the assistant says nothing about Boaz's data. "It stays on-device" works.

I think I got lucky with the wording rather than designing it. The rule answers a privacy question, and I had put a privacy claim on the card. The claim happened to be about the implementation.

The gist's fix is to delete the strings that talk about your stack. That assumes the copy is only copy. Mine was also the input to a rule, and the rule depended on it.

The fix is small: put the promise on the card in the rule's own vocabulary, and the copy can be audited without breaking a query path.

One site, one rule, one word. The part I would keep: when you audit copy, ask what else reads it. If the answer changes when the wording changes, the wording was never only wording.

Source: https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb
