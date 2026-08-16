# Kizuki — Design Decisions

This isn't a style guide — `static/theme.css` already has the tokens. This is
the reasoning behind them: why the app looks and behaves the way it does,
written down so it doesn't only live in memory.

## Gold is not decoration

Gold is reserved for one meaning: a specific, dated achievement. It appears
in exactly two places — the longest exercise streak, and the single highest-mood
day on the dashboard chart. Nowhere else.

That restriction is the point. If gold showed up on every stat, every button,
every "nice job" moment, it would stop meaning anything — just another accent
color. Keeping it rare is what lets it actually represent something: a
specific day, a specific number, earned rather than decorative. The moment
gold starts appearing more often is the moment it stops meaning "the best of
what actually happened" and starts meaning nothing at all.

## The torii color exists because risk needed its own weight

The risk-day state on `/nudge` doesn't borrow gold, and it doesn't borrow a
generic warning red either. It uses a new, deliberately muted color — a
weathered vermillion, the color of a torii gate rather than a warning label.

A high-risk day matters — it's the day most likely to start a downward spiral,
the day where a small setback compounds into a bigger one. That deserves its
own visual weight, distinct from achievement (gold) and distinct from calm
(forest green). Reusing an existing color for this state would have either
diluted an existing meaning or borrowed alarm-red urgency that doesn't fit the
rest of the app's tone. A new, quieter color kept the seriousness without
turning the page into a warning label.

## Three empty states, three different voices

- *"Still gathering the record"* (`/nudge`, not enough data)
- *"Your journey is still taking shape"* (dashboard, no pattern insight yet)
- *"Nothing written yet"* (`/reflections`, no reflections logged)

These aren't interchangeable. Each one is written for the specific page it
lives on, not reused as a generic "no data" message. A copy-pasted status
line would have read like a system telling you something failed. Writing
each one separately meant each page could sound like it belonged to itself —
calm and specific, rather than a shared error state wearing three outfits.

## Streaks ignore the range filter on purpose

Every other number on the dashboard — averages, the chart, pattern insights —
responds to the week/month/all-time tabs. Streaks don't. They're always
computed on full history, regardless of which range is selected.

A streak is an accountability measure — it's supposed to represent an
unbroken record extending back through real time. If it reset or recalculated
every time you switched the range filter, it wouldn't be tracking anything
real anymore; it would just be describing whatever window you happened to be
looking at. That defeats what a streak is for. Streaks stay constant so they
keep meaning what they're supposed to mean, independent of how you're
currently viewing the rest of your data.

## What I'd change

Nothing, as of this writing. If that changes, this section is where it goes.