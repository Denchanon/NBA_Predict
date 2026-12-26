"""Model evaluation (Step 2.4; score() is already used by the Step 2.1 baseline)."""
from sklearn.metrics import accuracy_score, brier_score_loss, log_loss


def score(y_true, y_prob) -> dict:
    """Log loss, Brier score and accuracy for home-win probabilities.

    Lower is better for log loss and Brier; accuracy counts p > 0.5 as a home-win pick.
    """
    y_prob = list(y_prob)
    return {
        "log_loss": log_loss(y_true, y_prob, labels=[0, 1]),
        "brier": brier_score_loss(y_true, y_prob),
        "accuracy": accuracy_score(y_true, [p > 0.5 for p in y_prob]),
    }


def plot_calibration(y_true, y_prob, path: str) -> None:
    """TODO: save a calibration plot. Hint: sklearn.calibration.calibration_curve"""
    raise NotImplementedError
