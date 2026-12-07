import sqlite3
from decimal import Decimal
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "analytics.db"


def create_analytics_database():
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS market_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            window_start INTEGER NOT NULL,
            window_end INTEGER NOT NULL,
            window_seconds INTEGER NOT NULL,

            symbol TEXT NOT NULL,

            trade_count INTEGER NOT NULL,
            total_volume REAL NOT NULL,
            aggressive_buy_volume REAL NOT NULL,
            aggressive_sell_volume REAL NOT NULL,
            net_aggressive_volume REAL NOT NULL,
            vwap REAL NOT NULL,

            best_bid REAL NOT NULL,
            best_ask REAL NOT NULL,
            mid_price REAL NOT NULL,
            spread REAL NOT NULL,

            bid_depth REAL NOT NULL,
            ask_depth REAL NOT NULL,
            imbalance REAL NOT NULL,

            trade_imbalance REAL,
            spread_bps REAL
        )
        """
    )

    connection.commit()
    connection.close()


def insert_metrics(metrics):
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO market_metrics (
            window_start,
            window_end,
            window_seconds,
            symbol,

            trade_count,
            total_volume,
            aggressive_buy_volume,
            aggressive_sell_volume,
            net_aggressive_volume,
            vwap,

            best_bid,
            best_ask,
            mid_price,
            spread,

            bid_depth,
            ask_depth,
            imbalance,
            trade_imbalance,
            spread_bps
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            metrics["window_start"],
            metrics["window_end"],
            metrics["window_seconds"],
            metrics["symbol"],

            metrics["trade_count"],
            float(metrics["total_volume"]),
            float(metrics["aggressive_buy_volume"]),
            float(metrics["aggressive_sell_volume"]),
            float(metrics["net_aggressive_volume"]),
            float(metrics["vwap"]),

            float(metrics["best_bid"]),
            float(metrics["best_ask"]),
            float(metrics["mid_price"]),
            float(metrics["spread"]),

            float(metrics["bid_depth"]),
            float(metrics["ask_depth"]),
            float(metrics["imbalance"]),
            float(metrics["trade_imbalance"]),
            float(metrics["spread_bps"]),
        ),
    )

    connection.commit()
    connection.close()