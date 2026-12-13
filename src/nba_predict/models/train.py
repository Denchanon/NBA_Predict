"""Train the game model (Step 2.4).

Run: python -m nba_predict.models.train
"""


def time_split(df, test_season: str):
    """TODO: train = seasons before test_season, test = test_season. No random split."""
    raise NotImplementedError


def train_logistic(X_train, y_train):
    """TODO: StandardScaler + LogisticRegression in a sklearn Pipeline."""
    raise NotImplementedError


def main() -> None:
    # TODO: load features -> split -> train -> evaluate -> save with joblib to models_store/
    raise NotImplementedError


if __name__ == "__main__":
    main()
