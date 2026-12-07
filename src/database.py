import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "database" / "crypto.db"


def create_database():
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    # -------------------------
    # Trade table
    # -------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS crypto_trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            event_time INTEGER NOT NULL,
            symbol TEXT NOT NULL,
            trade_id INTEGER NOT NULL UNIQUE,
            price TEXT NOT NULL,
            quantity TEXT NOT NULL,
            trade_time INTEGER NOT NULL,
            buyer_is_maker INTEGER NOT NULL
        )
        """
    )

    # -------------------------
    # Order book snapshots
    # -------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS order_book_snapshots (
            snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,

            timestamp INTEGER NOT NULL,
            symbol TEXT NOT NULL,

            last_update_id INTEGER NOT NULL,

            best_bid TEXT NOT NULL,
            best_ask TEXT NOT NULL,

            mid_price TEXT NOT NULL,
            spread TEXT NOT NULL,

            bid_depth TEXT NOT NULL,
            ask_depth TEXT NOT NULL,

            imbalance TEXT NOT NULL
        )
        """
    )

    # -------------------------
    # Order book levels
    # -------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS order_book_levels (
            level_id INTEGER PRIMARY KEY AUTOINCREMENT,

            snapshot_id INTEGER NOT NULL,

            side TEXT NOT NULL,
            price TEXT NOT NULL,
            quantity TEXT NOT NULL,

            level_rank INTEGER NOT NULL,

            FOREIGN KEY (snapshot_id)
                REFERENCES order_book_snapshots(snapshot_id)
        )
        """
    )

    connection.commit()
    connection.close()


def insert_trade(event):
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO crypto_trades (
            event_type,
            event_time,
            symbol,
            trade_id,
            price,
            quantity,
            trade_time,
            buyer_is_maker
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event["event_type"],
            event["event_time"],
            event["symbol"],
            event["trade_id"],
            event["price"],
            event["quantity"],
            event["trade_time"],
            event["buyer_is_maker"],
        ),
    )

    connection.commit()
    connection.close()


def insert_order_book_snapshot(
    symbol,
    timestamp,
    order_book,
    levels=10,
):
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    try:
        summary = order_book.summary(levels)

        # Insert the snapshot itself.
        cursor.execute(
            """
            INSERT INTO order_book_snapshots (
                timestamp,
                symbol,
                last_update_id,
                best_bid,
                best_ask,
                mid_price,
                spread,
                bid_depth,
                ask_depth,
                imbalance
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp,
                symbol,
                summary["last_update_id"],
                str(summary["best_bid"]),
                str(summary["best_ask"]),
                str(summary["mid_price"]),
                str(summary["spread"]),
                str(summary["bid_depth"]),
                str(summary["ask_depth"]),
                str(summary["imbalance"]),
            ),
        )

        snapshot_id = cursor.lastrowid

        # Store the top N bid levels.
        for rank, (price, quantity) in enumerate(
            order_book.top_bids(levels),
            start=1,
        ):
            cursor.execute(
                """
                INSERT INTO order_book_levels (
                    snapshot_id,
                    side,
                    price,
                    quantity,
                    level_rank
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    snapshot_id,
                    "bid",
                    str(price),
                    str(quantity),
                    rank,
                ),
            )

        # Store the top N ask levels.
        for rank, (price, quantity) in enumerate(
            order_book.top_asks(levels),
            start=1,
        ):
            cursor.execute(
                """
                INSERT INTO order_book_levels (
                    snapshot_id,
                    side,
                    price,
                    quantity,
                    level_rank
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    snapshot_id,
                    "ask",
                    str(price),
                    str(quantity),
                    rank,
                ),
            )

        connection.commit()

        return snapshot_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()