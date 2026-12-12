# An Editable Figure Needs Names
Tag: ui-direction
Subtitle: Qwen-SVG argues for editable output, so I audited my own figures and found that not one of their parts can be named.
---
![An editable figure needs names. The left panel shows three cards each wrapped in its own group with an id on it, id cue-strip, id legend and id footer, so a selector reaches one group instead of the whole file. The right panel shows a grid of thirteen small figure thumbnails, with 471 text labels in 682 drawn elements, 2 groups across all 13 figures and 0 ids, so no part can be named. A strip along the bottom records what the browser does with the palette: inlined in the page the token resolves to rgb(27, 60, 255), referenced by an img tag it resolves to rgb(0, 0, 0), and with a literal fallback in the var() it resolves to rgb(27, 60, 255) again.](/content/posts/assets/2026-12-12-an-editable-figure-needs-names/parts-you-can-name.svg)

The useful part of the HN thread is the complaint, not the fidelity argument. Earlier models were disliked for producing output nobody could edit: all curves, no shapes, nothing recolorable by hand. Editable in practice means the file has parts you can name. One caveat: the repository ships a README and a 37 MB technical report, no weights and no LICENSE file, so the model is not runnable yet.

Thirteen figures live on this site and not one of them names a part. 471 text labels across 682 drawn elements, and two group elements, both in a figure from November. Zero ids on anything a script could point at. My recolouring method is to find the hex and edit it, which is searching, not editing.

Two things make that worse. My stylesheet defines seventeen colour tokens and no JavaScript hardcodes a hex, so the stylesheet treats a colour as a name. Figures go the other way: they inline literal hexes, and six of the thirteen carry palettes the site no longer uses.

Browser behaviour is the second problem, and I had been ignoring it. A figure loaded through `<img>` is a separate document, so the host page's custom properties never reach it. I measured this in Chromium: the same bytes inlined resolve `--cobalt` to rgb(27, 60, 255), and behind an `<img>` the same declaration resolves to rgb(0, 0, 0), because the fill is invalid and falls back to black. Above, every `var()` carries a literal fallback, which is why that figure renders at all.

So the file format was never the constraint. What constrains me is that I write figures as flat lists of shapes, and a flat list has no parts. My fix is unglamorous: wrap each part in a group, put an id on it, and give every colour its own default inside the file. Then a script can find the part, and a copy edit cannot silently invalidate the figure.

Sources: https://github.com/QwenLM/Qwen-SVG , https://arxiv.org/abs/2612.15631
