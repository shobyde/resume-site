# The Scraper Was the Interface
Tag: project
Subtitle: When AR BookFind switched to Razor Pages, one scraper file absorbed the change so the quiz app's parent-review flow never had to move.
---
I checked one November morning and the parent search page was throwing a 404. AR BookFind, the source of book levels and point values, had been rewritten. The old endpoints my scraper called, `UserType.aspx` and `bookdetail.aspx?q=...`, were gone.

This is the cost of scraping someone else's site. What interested me was how little of my own code had to change. The migration landed in one file, `~/apps/ar-quiz/arfetch.py`; the Flask app parents and kids use did not move. That was not luck. It was an interface I had drawn, mostly by accident, a year earlier.

## The boundary was a dictionary shape

`arfetch.py` exposes four functions: `new_session`, `search_books`, `book_detail`, and `quiz_and_points`. The app calls only those. It never sees an HTML page. `book_detail` returns a dictionary keyed with the names `lblBookTitle`, `lblAuthor`, `lblQuizNumber`, `lblBookLevel`, `lblPoints`, and so on. Those `lbl` names are leftovers from the old site's ASP.NET label controls. They outlived the site that produced them.

When the markup changed, I had one question: could the new pages still fill that dictionary? If yes, `app.py` stays untouched. The rewritten scraper uses four Razor-Page endpoints. `GET /UserType` returns an antiforgery token in a hidden `__RequestVerificationToken` input. A POST to `/UserType?handler=Select` with `userType=Teacher` switches to the view that exposes more book data. `GET /Search?q=...` returns result blocks with `.result-item` as the marker; `GET /BookDetail/<id>` returns the detail page.

Extraction is regex over those blocks. `search_books` splits on `<div class="result-item">` and pulls title, author, quiz number, book level (`BL:`), points (`AR Pts:`), and interest level from each chunk. `book_detail` reads `<h1 class="bd-title">`, `<p class="bd-description">`, and `<th>`/`<td>` pairs for ATOS level and word count.

The fragile part is the text inside the blocks. The site HTML-escapes entities, so `+` arrives as `&#x2B;` and an em dash as `&#x2014;`. Every field goes through `_clean()`, which strips tags and runs `html.unescape()`. Without it, interest levels like `MG+` land in the database as `MG&#x2B;`. A parent would notice weeks later, when a filtered list quietly drops books.

![The rewritten upstream site, the rewritten scraper, and the unchanged consumer](/content/posts/assets/2026-12-14-the-scraper-was-the-interface/boundary.svg)

## What I kept stable on purpose

I kept the public API signatures too. `search_books` still takes a session and a keyword string and returns a list of dicts. `book_detail` still takes a detail path and returns the `lbl*` keys. `quiz_and_points` still converts those keys to typed numbers. The detail path itself is passed through as an opaque string: `app.py` stores it in the `books.detail_path` column and hands it back on a later request. The consumer does not parse it, so the scraper was free to change what that path means.

That choice kept the app-side call sites still. `/admin/attach` does `arfetch.book_detail(s, detail_path)` then `arfetch.quiz_and_points(clean)`, inserts into `books`, and calls `gen_quiz()`, which writes a quiz with status `pending` for a parent to approve. None of that code knows Razor Pages exist.

The trade-off is real. That dictionary shape is ugly and tied to a vendor's old control names. A fresh design would return typed dataclasses, with parsing and validation at the edge. I did not do that, and I would not retrofit it now just for cleanliness. Keeping the shape meant a broken upstream integration became a one-day fix instead of a change to quiz generation, approval, and points math. For a tool running on a home server for one family, that is the right trade.

## Where the app is still soft

The quiz generator has its own failure mode. `gen_quiz()` asks GLM over OpenCode Go for a JSON array, retries three times with a two-second sleep, strips code fences, and slices between the first `[` and last `]` before parsing. A model that spends its token budget on reasoning returns empty content, so the retry loop is load-bearing. So is parent review: I have seen generated distractors put the wrong character in a book's scene, which is why nothing reaches a kid without approval.

Points are awarded once per book. `submit()` sums prior `points_earned` for that reader and book and clamps the new award to `max(0, points - already)`, so a retest cannot farm points. The pass threshold comes from `ARQUIZ_PASS_THRESHOLD`, defaulting to 0.6.

One question is still open: answer-letter skew. A generated quiz once came back with eight of ten answers on the same letter. There is no shuffle in `app.py`; answers reach the kid exactly as the model emitted them. I want to permute choices and rewrite the answer index at generation time, but that means migrating stored quizzes, which I have not done. That change belongs in the app, not the scraper.

The lesson is narrower than "write clean interfaces." The useful boundary survives a vendor changing its mind. Mine could have been a dictionary of badly named keys, and it held. The quiz logic, approval gate, and points ledger held with it. In a scraper, function signatures matter more than internals, because the internals are what the upstream owner can break without telling you.

I re-derived the figure's counts from the app's source with `scripts/check_figure_scraper_boundary.py`. If a later edit changes a number, the check fails rather than leaving a figure that disagrees with the code.
