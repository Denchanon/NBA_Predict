"""Model evaluation (Step 2.4)."""


def score(y_true, y_prob) -> dict:
    """TODO: return log loss, Brier score and accuracy.

    Hint: sklearn.metrics.log_loss, brier_score_loss, accuracy_score
    """
    raise NotImplementedError


def plot_calibration(y_true, y_prob, path: str) -> None:
    """TODO: save a calibration plot. Hint: sklearn.calibration.calibration_curve"""
    raise NotImplementedError
