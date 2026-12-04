import pytest

from aqi.metrics import evaluate


def test_evaluate_accepts_valid_categories():
    result = evaluate([0, 4, 5], [0, 5, 3])
    assert result["n"] == 3
    assert result["severe_recall"] == 0.5


@pytest.mark.parametrize("truth,prediction", [([], []), ([0], [0, 1]), ([0], [6]), ([1], [1.9]), ([[0]], [[0]])])
def test_evaluate_rejects_invalid_category_inputs(truth, prediction):
    with pytest.raises(ValueError):
        evaluate(truth, prediction)


def test_severe_precision_counts_false_alarms():
    result = evaluate([4, 1, 5], [4, 5, 3])
    assert result["severe_recall"] == 0.5
    assert result["severe_precision"] == 0.5


def test_severe_precision_is_undefined_without_severe_predictions():
    import math
    assert math.isnan(evaluate([4, 0], [3, 0])["severe_precision"])
