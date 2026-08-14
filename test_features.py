import pandas as pd
from features import build_features, add_risk_label, is_data_ready, find_patterns

def test_build_features_lag_is_correct():
    df = pd.DataFrame({
        'date': ['2026-01-01', '2026-01-02', '2026-01-03'],
        'sleep_hours': [7.0, 6.5, 8.0],
        'exercise': [1, 0, 1],
        'mood': [3, 2, 4],
        'work_hours': [8.0, 8.0, 8.0],
        'reading': [0, 1, 0],
        'reflection': [None, None, None],
    })

    result = build_features(df)

    assert pd.isna(result.loc[0, 'sleep_hours_lag1'])
    assert result.loc[1, 'sleep_hours_lag1'] == 7.0
    assert result.loc[2, 'sleep_hours_lag1'] == 6.5

def test_build_features_does_not_mutate_input():
    # This test exists specifically because of your Day 5 .copy() bug —
    # it locks in that build_features() never modifies the caller's original df
    df = pd.DataFrame({
        'date': ['2026-01-01', '2026-01-02'],
        'sleep_hours': [7.0, 6.5],
        'exercise': [1, 0],
        'mood': [3, 2],
        'work_hours': [8.0, 8.0],
        'reading': [0, 1],
        'reflection': [None, None],
    })

    original_columns = list(df.columns)

    result = build_features(df)
    assert list(df.columns) == original_columns

def test_add_risk_label_matches_rule():
    df = pd.DataFrame({
        'date': ['2026-01-01', '2026-01-02', '2026-01-03'],
        'sleep_hours': [7.0, 6.5, 8.0],
        'exercise': [0, 0, 1],   # rows 0 and 1 have exercise == 0
        'mood': [2, 5, 1],        # row 0 has mood <= 2 too; row 1 doesn't; row 2 has exercise == 1
        'work_hours': [8.0, 8.0, 8.0],
        'reading': [0, 1, 0],
        'reflection': [None, None, None],
    })

    result = add_risk_label(df)
    assert result.loc[0, 'risk_day'] == 1
    assert result.loc[1, 'risk_day'] == 0
    assert result.loc[2, 'risk_day'] == 0


def test_is_data_ready_boundary():
    exactly_enough = pd.DataFrame({'mood': [3] * 60})
    too_few = pd.DataFrame({'mood': [3] * 59})

    assert is_data_ready(exactly_enough, min_rows=60) == True
    assert is_data_ready(too_few, min_rows=60) == False

def test_find_patterns_excludes_small_groups():
    df = pd.DataFrame({
        'exercise': [1, 1, 1, 0, 0, 0],
        'reading':  [0, 0, 0, 0, 0, 0],
        'mood':     [5, 5, 5, 1, 1, 1],   # huge mood difference, but groups are too small
    })

    patterns = find_patterns(df, min_group_size=5, min_mood_diff=0.5)

    assert patterns == []

def test_find_patterns_excludes_small_differences():
    df = pd.DataFrame({
        'exercise': [1] * 6 + [0] * 6,
        'reading':  [0] * 12,
        'mood':     [3.1] * 6 + [3.0] * 6,   # difference of 0.1, under the 0.5 bar
    })

    patterns = find_patterns(df, min_group_size=5, min_mood_diff=0.5)

    assert patterns == []


print(test_build_features_lag_is_correct())
print(test_build_features_does_not_mutate_input())
print(test_add_risk_label_matches_rule())
print(test_is_data_ready_boundary())
print(test_find_patterns_excludes_small_groups())
print(test_find_patterns_excludes_small_differences())