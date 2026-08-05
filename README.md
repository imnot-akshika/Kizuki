# Kizuki — Smart Habit Tracker with Predictive Nudges

A personal Flask + SQLite habit tracker that logs daily sleep, exercise, mood,
work hours, and reading, and — once enough history exists — trains a baseline
model to flag potential "risk days."

## How it works

- Log daily habits via `/log`
- View history and summary stats via `/dashboard`
- Get a risk prediction via `/nudge` (once enough data exists)
- Manually retrain the model via `/retrain`

## Risk day definition

A day is labeled a "risk day" if `exercise == 0 AND mood <= 2` — i.e., a day
where exercise was skipped *and* mood was low. This composite rule was chosen
over a single-metric threshold (e.g., mood alone) because it's meant to
capture habit breakdown specifically, not just a bad mood day, and it's simple
enough to validate and reason about with a small dataset.

## Data readiness threshold

The app requires at least 60 logged days before attempting any prediction
(`is_data_ready()` in `features.py`). Below that, `/nudge` shows an honest
"not enough data yet" message instead of a prediction. This threshold isn't
a formula — it reflects that a time-based 80/20 train/test split on fewer
rows leaves too few test examples to trust any evaluation metric.

## Known limitations

- The baseline logistic regression model was evaluated on a 6-row test set
  during initial development and showed 0% recall on the risk-day class —
  it did not correctly identify any actual risk days in that test. This is
  expected at low row counts, not a sign the approach is broken, but it means
  predictions should not be trusted until the model has been retrained on a
  substantially larger dataset and re-evaluated.
- Features are engineered from lag/rolling values over *past* days only, to
  avoid leaking future information into predictions — see `features.py`.
- Retraining is manual by design (`/retrain`), not automatic, so the model
  in use may lag behind the latest logged data until deliberately retrained.