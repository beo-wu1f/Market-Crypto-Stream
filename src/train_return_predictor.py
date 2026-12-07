import sqlite3

import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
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

TARGET = "next_return"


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
            next_return,
            dataset_split
        FROM prediction_dataset_v2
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
            ("regressor", LinearRegression()),
        ]
    )

    # Train the regression model.
    model.fit(X_train, y_train)

    # Predict TEST returns.
    predictions = model.predict(X_test)

    # ------------------------------------------------
    # MODEL PERFORMANCE
    # ------------------------------------------------

    model_mae = mean_absolute_error(
        y_test,
        predictions
    )

    model_rmse = mean_squared_error(
        y_test,
        predictions
    ) ** 0.5

    # ------------------------------------------------
    # BASELINE
    # ------------------------------------------------
    #
    # The baseline always predicts the average
    # TRAIN return.
    #
    # This gives us a simple "do nothing" benchmark.
    # ------------------------------------------------

    baseline_prediction = y_train.mean()

    baseline_predictions = [baseline_prediction] * len(y_test)

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_predictions
    )

    baseline_rmse = mean_squared_error(
        y_test,
        baseline_predictions
    ) ** 0.5

    # ------------------------------------------------
    # RESULTS
    # ------------------------------------------------

    print("\n=== RETURN REGRESSION ===")

    print(
        f"TEST observations: {len(y_test)}"
    )

    print("\n--- MODEL ---")

    print(
        f"MAE:  {model_mae:.8f}"
    )

    print(
        f"RMSE: {model_rmse:.8f}"
    )

    print("\n--- BASELINE ---")

    print(
        f"MAE:  {baseline_mae:.8f}"
    )

    print(
        f"RMSE: {baseline_rmse:.8f}"
    )

    print("\n--- BASELINE COMPARISON ---")

    mae_improvement = (
        (baseline_mae - model_mae)
        / baseline_mae
        * 100
    )

    rmse_improvement = (
        (baseline_rmse - model_rmse)
        / baseline_rmse
        * 100
    )

    print(
        f"MAE improvement:  {mae_improvement:.2f}%"
    )

    print(
        f"RMSE improvement: {rmse_improvement:.2f}%"
    )


if __name__ == "__main__":
    main()