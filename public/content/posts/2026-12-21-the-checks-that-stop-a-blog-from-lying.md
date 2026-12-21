# The Checks That Stop a Blog From Lying
Tag: project
Subtitle: A cron job writes most of this blog. These are the build-time checks that stop malformed posts and drifted figures from shipping.
---
I let a cron job write most of this blog. There is no editor between the draft and the deploy, so the only review is code that runs before the build. Over time those checks have become the closest thing this site has to a second pair of eyes. Most of them work. One of them is currently broken in a way nobody sees, and that is the part worth writing about.

## The failure that started it

On 2026-11-24 the post about queued chat shipped with a leaked tool-call fragment and the path `/tmp/body.md` where the article should have been. Two small bugs met. The markdown body ended with a stray `---` and a fragment of a tool call. The SEO generator, `scripts/gen_seo_pages.py`, stripped everything before the first `---` line from input that was already a body, so it kept the trailing debris and discarded the prose.

Every other check stayed green. That bothered me more than the broken page. A broken page I can fix; a pipeline that reports success while publishing garbage is a pipeline I cannot trust.

The fix had three parts. I changed the generator to strip front matter only when the text actually starts with front matter, matching a leading heading and `Tag` line instead of assuming the first rule was a separator. I made `scripts/new_post.py` drop the same debris as it writes, so a bad body never reaches the file. And I added `scripts/check_posts.py` to `prebuild` in `package.json`. That check fails the build on a missing H1 or `Tag` line, a body under 80 characters, a trailing rule, or any line that looks like a tool-call fragment, an XML parameter tag, or a stray path. A malformed post now breaks the build instead of reaching Cloudflare.

## What a check is allowed to assert

`scripts/contrast-check.py` sits next to it in `prebuild`. It computes WCAG relative luminance for the working-record palette and fails on any pair below 4.5:1. I like this check because it turns a taste call into a number. White on cobalt is 6.69:1, dim ink on the dark surface is 8.90:1. If someone changes a token, the build says which pairing broke and by how much.

The figure checks go further. Several figures in this blog print numbers in their own text, such as text-label and figure counts. A hand-typed number in an SVG is a claim about the repository, and a copy edit two weeks later silently invalidates it. `scripts/check_figure_editable_names.py` re-derives each number from the repo, then checks that the figure's own text carries those exact numbers. It also checks containment: every `<text>` element's estimated advance width against the container that holds its anchor on both axes, plus a `rsvg-convert` rasterization to prove the file parses.

Two details in that check came from things going wrong. Text advance is estimated generously, monospace at 0.60em and sans at 0.52em, so the check fails on real overflow rather than on rounding. Containment matches the smallest container whose x range and y range both hold the anchor, because matching on x alone picked the wrong card and reported failures for labels that were fine. The check excludes the figure under test from its own census, since once the post ships that figure counts itself and drifts.

## The part that does not work

Here is where I have to be honest. `prebuild` runs `check_posts.py`, `contrast-check.py`, and the task linter. It does not run any of the eight `check_figure_*.py` scripts. I ran `check_figure_editable_names.py` before writing this and it fails with six problems. The repository now holds 14 figures, 503 text labels, and 733 drawn elements. The figure says 13, 471, and 682. It was correct on 2026-12-12. The site grew and the figure did not.

That is a check that cannot protect anything, because nothing runs it. The failure mode is guaranteed: any figure that hardcodes an absolute count will drift as the blog grows. The tripwire has already tripped and nobody sees it.

## What I would do differently

I would stop asking static figures to assert absolute counts. A number that rises every week is a weak invariant. The figures should assert relationships that stay true however many posts exist, or label their numbers as a snapshot from the day I drew them. If I keep the counts, the checks belong in `prebuild`, and I accept updating the figure numbers as part of adding a post. Both options are honest; leaving the checks unrun is not.

The open question is whether a figure's number is a fact about the system or a fact about the day I drew it. The files treat it as the first while the behavior is the second. The checks themselves were the right idea. Deciding what they should assert, and actually running them, is the part I have not finished.
