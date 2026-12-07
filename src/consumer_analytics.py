import json
import time
from decimal import Decimal

import requests
from kafka import KafkaConsumer

from order_book import OrderBook

from analytics_database import (
    create_analytics_database,
    insert_metrics,
)

KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"

TRADE_TOPIC = "crypto-trades"
ORDERBOOK_TOPIC = "crypto-orderbook"

TRADE_GROUP_ID = "crypto-market-analytics-trades"
ORDERBOOK_GROUP_ID = "crypto-market-analytics-orderbook"

BINANCE_SNAPSHOT_URL = (
    "https://api.binance.com/api/v3/depth"
    "?symbol=BTCUSDT&limit=5000"
)

WINDOW_SECONDS = 5
ORDER_BOOK_LEVELS = 10


def create_trade_consumer():
    return KafkaConsumer(
        TRADE_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id=TRADE_GROUP_ID,
        value_deserializer=lambda value: json.loads(
            value.decode("utf-8")
        ),
    )


def create_orderbook_consumer():
    return KafkaConsumer(
        ORDERBOOK_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id=ORDERBOOK_GROUP_ID,
        value_deserializer=lambda value: json.loads(
            value.decode("utf-8")
        ),
    )

def poll_with_recovery(consumer, create_consumer, **kwargs):
    """
    Poll Kafka and recreate the consumer if kafka-python
    encounters the Python 3.13 invalid file descriptor issue.
    """

    try:

        messages = consumer.poll(**kwargs)

        return consumer, messages

    except ValueError as error:

        if "Invalid file descriptor" not in str(error):
            raise

        print()
        print(
            "[Kafka] Consumer connection became invalid."
        )

        print(
            "[Kafka] Recreating consumer..."
        )

        try:
            consumer.close()
        except Exception:
            pass

        time.sleep(1)

        consumer = create_consumer()

        print(
            "[Kafka] Consumer recreated successfully."
        )

        return consumer, {}

def get_orderbook_snapshot():
    print("Fetching Binance order-book snapshot...")

    response = requests.get(
        BINANCE_SNAPSHOT_URL,
        timeout=10,
    )

    response.raise_for_status()

    snapshot = response.json()

    print(
        f"Snapshot received | "
        f"Update ID: {snapshot['lastUpdateId']}"
    )

    return snapshot


def synchronize_order_book(consumer, order_book):
    """
    Synchronize our local OrderBook with Binance's REST snapshot
    and the incremental order-book events stored in Kafka.
    """

    print()
    print("Synchronizing analytics order book...")
    print()

    while True:

        snapshot = get_orderbook_snapshot()

        snapshot_update_id = snapshot["lastUpdateId"]

        buffered_events = []

        print(
            f"Waiting for order-book events beyond "
            f"snapshot update {snapshot_update_id}..."
        )

        while True:

            consumer, messages = poll_with_recovery(
                consumer,
                create_orderbook_consumer,
                timeout_ms=1000,
                max_records=100,
            )
            for _, records in messages.items():

                for message in records:

                    event = message.value

                    first_update_id = event["first_update_id"]
                    final_update_id = event["final_update_id"]

                    # Event is completely older than snapshot.
                    if final_update_id <= snapshot_update_id:
                        continue

                    buffered_events.append(event)

                    # We have reached the point where the
                    # event stream can bridge the snapshot.
                    if final_update_id >= snapshot_update_id + 1:
                        break

                if buffered_events:
                    break

            if buffered_events:
                break

        # Find the first event that is capable of bridging
        # the REST snapshot.
        first_event = None

        for event in buffered_events:

            first_update_id = event["first_update_id"]
            final_update_id = event["final_update_id"]

            if (
                first_update_id
                <= snapshot_update_id + 1
                <= final_update_id
            ):
                first_event = event
                break

        if first_event is None:

            print(
                "Could not find a valid bridge event."
            )

            print(
                "Taking a new snapshot and retrying..."
            )

            continue

        # Load the REST snapshot.
        order_book.load_snapshot(snapshot)

        print(
            f"Loaded snapshot | "
            f"Update ID: {order_book.last_update_id}"
        )

        # Apply the bridge event.
        result = order_book.apply_update(
            {
                "U": first_event["first_update_id"],
                "u": first_event["final_update_id"],
                "b": first_event["bids"],
                "a": first_event["asks"],
            }
)
        if result != "applied":

            print(
                f"Bridge event failed: {result}"
            )

            continue

        # Apply any remaining buffered events.
        first_event_seen = False

        for event in buffered_events:

            if not first_event_seen:

                if event is first_event:
                    first_event_seen = True

                continue

            result = order_book.apply_update(
                {
                    "U": event["first_update_id"],
                    "u": event["final_update_id"],
                    "b": event["bids"],
                    "a": event["asks"],
                }
            )

            if result == "gap":

                print(
                    "Gap detected while synchronizing."
                )

                break

        else:

            print()
            print(
                "Analytics order book synchronized successfully!"
            )

            print(
                f"Last update ID: "
                f"{order_book.last_update_id}"
            )

            print()

            return consumer


def process_trade(event, metrics):
    """
    Add one trade to the current analytics window.
    """

    price = Decimal(event["price"])
    quantity = Decimal(event["quantity"])

    metrics["trade_count"] += 1
    metrics["total_volume"] += quantity
    metrics["quote_volume"] += price * quantity

    if event["buyer_is_maker"]:

        # Buyer is maker.
        # Seller was aggressive.
        metrics["aggressive_sell_volume"] += quantity

    else:

        # Buyer was aggressive.
        metrics["aggressive_buy_volume"] += quantity



def build_metrics(metrics, order_book, window_start):
    """
    Build one complete analytics record for the current
    5-second window.
    """

    window_end = int(time.time())

    # -------------------------------------------------
    # Trade metrics
    # -------------------------------------------------

    total_volume = metrics["total_volume"]
    quote_volume = metrics["quote_volume"]

    if total_volume > 0:
        vwap = quote_volume / total_volume
    else:
        vwap = Decimal("0")

    aggressive_buy = metrics[
        "aggressive_buy_volume"
    ]

    aggressive_sell = metrics[
        "aggressive_sell_volume"
    ]

    net_aggressive_volume = (
        aggressive_buy - aggressive_sell
    )

    # Normalized trade imbalance
    trade_volume_total = (
        aggressive_buy + aggressive_sell
    )

    if trade_volume_total > 0:
        trade_imbalance = (
            (aggressive_buy - aggressive_sell)
            / trade_volume_total
        )
    else:
        trade_imbalance = Decimal("0")

    # -------------------------------------------------
    # Order-book metrics
    # -------------------------------------------------

    summary = order_book.summary(
        levels=ORDER_BOOK_LEVELS
    )

    best_bid = summary["best_bid"]
    best_ask = summary["best_ask"]
    mid_price = summary["mid_price"]

    if mid_price is not None and mid_price > 0:

        spread_bps = (
            (best_ask - best_bid)
            / mid_price
        ) * Decimal("10000")

    else:

        spread_bps = Decimal("0")

    # -------------------------------------------------
    # Combined analytics record
    # -------------------------------------------------

    return {
        "window_start": window_start,
        "window_end": window_end,
        "window_seconds": WINDOW_SECONDS,

        "symbol": "BTCUSDT",

        # Trade metrics
        "trade_count": metrics["trade_count"],
        "total_volume": total_volume,
        "aggressive_buy_volume": aggressive_buy,
        "aggressive_sell_volume": aggressive_sell,
        "net_aggressive_volume": net_aggressive_volume,
        "vwap": vwap,
        "trade_imbalance": trade_imbalance,

        # Order-book metrics
        "best_bid": best_bid,
        "best_ask": best_ask,
        "mid_price": mid_price,
        "spread": summary["spread"],
        "spread_bps": spread_bps,
        "bid_depth": summary["bid_depth"],
        "ask_depth": summary["ask_depth"],
        "imbalance": summary["imbalance"],
    }


def print_metrics(record):

    print("=" * 80)
    print("BTCUSDT MARKET MICROSTRUCTURE")
    print("=" * 80)

    print()
    print("TRADES")
    print("-" * 80)

    print(
        f"Trade count:             "
        f"{record['trade_count']}"
    )

    print(
        f"Total volume:            "
        f"{record['total_volume']:.8f} BTC"
    )

    print(
        f"Aggressive buy volume:   "
        f"{record['aggressive_buy_volume']:.8f} BTC"
    )

    print(
        f"Aggressive sell volume:  "
        f"{record['aggressive_sell_volume']:.8f} BTC"
    )

    print(
        f"Net aggressive volume:   "
        f"{record['net_aggressive_volume']:+.8f} BTC"
    )
    print(
        f"Trade imbalance:         "
        f"{record['trade_imbalance']:+.4f}"
    )

    print(
        f"VWAP:                    "
        f"${record['vwap']:.2f}"
    )

    print()
    print("ORDER BOOK")
    print("-" * 80)

    print(
        f"Best bid:                "
        f"${record['best_bid']}"
    )

    print(
        f"Best ask:                "
        f"${record['best_ask']}"
    )

    print(
        f"Mid price:               "
        f"${record['mid_price']}"
    )

    print(
        f"Spread:                  "
        f"${record['spread']}"
    )

    print(
        f"Spread (BPS):            "
        f"{record['spread_bps']:.4f}"
    )

    print(
        f"Bid depth (10):          "
        f"{record['bid_depth']:.8f} BTC"
    )

    print(
        f"Ask depth (10):          "
        f"{record['ask_depth']:.8f} BTC"
    )

    print(
        f"Imbalance (10):          "
        f"{record['imbalance']:.4f}"
    )

    print("=" * 80)
  


def reset_metrics():
    return {
        "trade_count": 0,
        "total_volume": Decimal("0"),
        "quote_volume": Decimal("0"),
        "aggressive_buy_volume": Decimal("0"),
        "aggressive_sell_volume": Decimal("0"),
    }



def main():

    create_analytics_database()

    trade_consumer = create_trade_consumer()
    orderbook_consumer = create_orderbook_consumer()

    order_book = OrderBook()

    print()
    print("=" * 80)
    print("BTCUSDT MARKET ANALYTICS")
    print("=" * 80)
    print()

    print(
        "Analytics consumers started."
    )

    print(
        "Synchronizing order book..."
    )

    orderbook_consumer = synchronize_order_book(
        orderbook_consumer,
        order_book,
    )
    print(
        "Waiting for trades and order-book updates..."
    )

    print()

    metrics = reset_metrics()

    window_start = time.monotonic()
    window_start_timestamp = int(time.time())

    while True:

        # -------------------------------------------------
        # Read trades
        # -------------------------------------------------

        trade_consumer, trade_messages = poll_with_recovery(
            trade_consumer,
            create_trade_consumer,
            timeout_ms=100,
            max_records=500,
        )
        for _, records in trade_messages.items():

            for message in records:

                process_trade(
                    message.value,
                    metrics,
                )

        # -------------------------------------------------
        # Read order-book updates
        # -------------------------------------------------
        orderbook_consumer, orderbook_messages = poll_with_recovery(
            orderbook_consumer,
            create_orderbook_consumer,
            timeout_ms=100,
            max_records=500,
        )

        for _, records in orderbook_messages.items():

            for message in records:

                event = message.value

                result = order_book.apply_update(
                    {
                        "U": event["first_update_id"],
                        "u": event["final_update_id"],
                        "b": event["bids"],
                        "a": event["asks"],
                    }
                )

                if result == "gap":

                    print()
                    print(
                        "⚠️ ORDER-BOOK GAP DETECTED"
                    )

                    print(
                        f"Current update: "
                        f"{order_book.last_update_id}"
                    )

                    print(
                        f"Incoming event: "
                        f"{event['first_update_id']}-"
                        f"{event['final_update_id']}"
                    )

                    print(
                        "Resynchronizing..."
                    )

                    orderbook_consumer = synchronize_order_book(
                        orderbook_consumer,
                        order_book,
                    )

                    break

        # -------------------------------------------------
        # 5-second analytics window
        # -------------------------------------------------

        if (
            time.monotonic() - window_start
            >= WINDOW_SECONDS
        ):

            record = build_metrics(
                metrics,
                order_book,
                window_start_timestamp,
            )

            print_metrics(record)

            insert_metrics(record)

            print("✓ Analytics persisted to SQLite")

            metrics = reset_metrics()

            window_start = time.monotonic()
            window_start_timestamp = int(time.time())


if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print()
        print("Stopping analytics consumer...")