# One Pass Per Book: The Points Ledger in a Homeschool Quiz App
Tag: project
Subtitle: A homeschool AR quiz app where the model drafts questions, a parent approves them, and the points ledger pays out only once per book.
---
I already wrote about the parent gate and the AR BookFind scraper for this app. What I left out is the part that breaks under real use: scoring a retest when a kid already passed the book. That is where a quiz generator becomes a ledger, and where I made the most interesting compromise in `~/apps/ar-quiz/app.py`.

The obvious way to award points is to check whether this attempt passed and add the book's AR points. That works until a child retakes a quiz for fun. Nothing in the UI stops a retake. `/take/<book_id>` looks up the latest approved quiz for the book, and `templates/take.html` posts the form to `/submit/<quiz_id>`. If `submit()` credited points on every pass, three retests of a 16-point book would quietly turn it into 48 points. On a home server, the ledger has to enforce itself.

## Paying the difference instead of the full amount

`submit()` scores the submitted letters against `questions`, computes `passed = (score / total) >= PASS_THRESHOLD` (default 0.6 from `ARQUIZ_PASS_THRESHOLD`), and only then reads the book's points. Before inserting the attempt, it queries `SUM(points_earned)` for that reader and book where `passed=1`, then sets `pts = max(0.0, pts - already)`. The first pass gets the full 16 points. A second pass gets 0. The attempt row still lands in `attempts` with its score and `passed=1`, so the child sees stars and the history stays honest while the points total does not move.

One consequence surprised me at first. Improving from a 60% pass to 100% on the same book earns no extra points, because `max(0, 0 - 0)` is 0. I think that is right: AR points belong to the book, and `attempt_stars()` already scores accuracy separately at 0.9, 0.7, and the pass threshold. Two numbers measure two things.

The live `arquiz.db` shows why the rule matters. Reader 2 passed book 11 (`Catching Fire`, 16 points) three times on 2026-12-02, scoring 9, 8, and 8 out of 10. The first attempt earned 16.0 points; both later passes earned 0.0. A unit test against a fresh temporary database cannot show this, because the bug only appears across multiple attempts over days.

## The sticker edge case

The reward UI has a second idea of "first pass," and it does not reuse the ledger query. On a pass, `submit()` checks for prior passing attempts on the same reader and book, excluding the current row with `id != (SELECT MAX(id) FROM attempts)`, and only sets `new_sticker` when that count is zero. Compare that with the points query: points are scoped to `reader_id` and `book_id`, while the sticker check reaches for a global `MAX(id)`. Under normal household use the two agree. If two readers submit at the same moment, they need not.

This is the trade-off I would fix first. `db()` opens one `sqlite3` connection per request and closes it in `teardown_appcontext`; the database is in `delete` journal mode. The read-then-insert in `submit()` has no explicit transaction. Two simultaneous requests from the same reader and book can both read `already = 0` and both award full points. Three kids on one LAN make that unlikely, but I would rather not lean on likelihood. Wrapping the points calculation and the insert in `BEGIN IMMEDIATE` makes the ledger atomic without changing the schema.

## What the parent still has to catch

Points are the mechanical part. The harder problem is trusting a generated comprehension quiz. `gen_quiz()` sends the title, author, and AR level to `glm-5.3-flash` over OpenCode Go, retries three times with a two-second sleep, strips markdown fences, and slices from the first `[` to the last `]` before parsing JSON. Those retries carry real weight: the model sometimes spends its token budget on reasoning and returns empty content. Quizzes land with `status='pending'`, and `/take/<book_id>` only selects `status='approved'`.

`templates/review.html` prints the full question list with the answer key marked, plus approve, regenerate, and reject buttons. That is where I catch a distractor that puts the wrong character in a scene. It is also where I see a statistical problem the app does not fix. Among the five approved quizzes in `arquiz.db`, one 10-question quiz has 7 answers on B, and another has 4 on A and 4 on D. `templates/take.html` renders choices in stored order, and `submit()` compares the submitted letter to `q["answer"]`. Nothing shuffles choices or remaps the answer. A kid who spots the bias can beat the quiz without reading the book.

Shuffling in `gen_quiz()` would fix new quizzes, but stored quizzes keep their original letter keys, and `review.html` highlights the answer by matching that letter. Fixing both means migrating `quizzes.questions`, which is why I have not done it. That is the question I keep coming back to: can a generated quiz measure reading comprehension when the answer distribution itself is a giveaway? I can gate what the model publishes and make the points ledger conservative. Making the questions themselves reliable still takes a parent reading every one.
