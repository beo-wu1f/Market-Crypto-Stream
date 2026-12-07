import sqlite3

import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "analytics.db"

FEATURES = [
    "trade_imbalance",
    "book_imbalance",
    "total_volume",
    "bid_depth",
    "ask_depth",
    "spread_bps",
]

TARGET = "meaningful_direction"


def load_data():
    connection = sqlite3.connect(DATABASE_PATH)

    query = """
        SELECT
            trade_imbalance,
            book_imbalance,
            total_volume,
            bid_depth,
            ask_depth,
            spread_bps,
            meaningful_direction,
            dataset_split
        FROM prediction_dataset_direction
    """

    dataframe = pd.read_sql_query(query, connection)

    connection.close()

    return dataframe


def main():

    dataframe = load_data()

    train_data = dataframe[
        dataframe["dataset_split"] == "TRAIN"
    ]

    test_data = dataframe[
        dataframe["dataset_split"] == "TEST"
    ]

    X_train = train_data[FEATURES].copy()
    y_train = train_data[TARGET]

    X_test = test_data[FEATURES].copy()
    y_test = test_data[TARGET]

    # Replace missing values caused by windows
    # where there were no trades.
    X_train["trade_imbalance"] = (
        X_train["trade_imbalance"].fillna(0)
    )

    X_test["trade_imbalance"] = (
        X_test["trade_imbalance"].fillna(0)
    )

    X_train["spread_bps"] = (
        X_train["spread_bps"].fillna(0)
    )

    X_test["spread_bps"] = (
        X_test["spread_bps"].fillna(0)
    )

    model = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(max_iter=1000)
            ),
        ]
    )

    model.fit(X_train, y_train)

    train_predictions = model.predict(X_train)
    test_predictions = model.predict(X_test)

    print("\n=== TRAIN CLASSIFICATION REPORT ===")

    print(
        classification_report(
            y_train,
            train_predictions,
            zero_division=0
        )
    )

    print("\n=== TEST CONFUSION MATRIX ===")

    print(
        confusion_matrix(
            y_test,
            test_predictions
        )
    )

    print("\n=== TEST CLASSIFICATION REPORT ===")

    print(
        classification_report(
            y_test,
            test_predictions,
            zero_division=0
        )
    )


if __name__ == "__main__":
    main()