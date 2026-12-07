import json
import time


import requests
from kafka import KafkaConsumer

from database import (
    create_database,
    insert_order_book_snapshot,
)
from order_book import OrderBook

from collection_config import COLLECTION_START_TIME


SYMBOL = "BTCUSDT"

KAFKA_TOPIC = "crypto-orderbook"
KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
KAFKA_GROUP_ID = "crypto-orderbook-reconstruction"

REST_URL = "https://api.binance.com/api/v3/depth"

SNAPSHOT_LIMIT = 5000

MAX_SNAPSHOT_RETRIES = 5
SNAPSHOT_RETRY_DELAY = 2

SNAPSHOT_INTERVAL = 5



def get_snapshot():

    for attempt in range(
        1,
        MAX_SNAPSHOT_RETRIES + 1,
    ):

        try:

            print(
                f"Requesting REST snapshot "
                f"(attempt {attempt}/"
                f"{MAX_SNAPSHOT_RETRIES})..."
            )

            response = requests.get(
                REST_URL,
                params={
                    "symbol": SYMBOL,
                    "limit": SNAPSHOT_LIMIT,
                },
                timeout=10,
            )

            response.raise_for_status()

            return response.json()

        except requests.RequestException as error:

            print(
                f"Snapshot request failed: {error}"
            )

            if attempt == MAX_SNAPSHOT_RETRIES:
                raise

            print(
                f"Retrying in "
                f"{SNAPSHOT_RETRY_DELAY} seconds..."
            )

            time.sleep(SNAPSHOT_RETRY_DELAY)


def create_kafka_consumer():
    return KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id=KAFKA_GROUP_ID,
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
    )

def poll_events(consumer):

    records = consumer.poll(
        timeout_ms=1000,
        max_records=1000,
    )

    events = []

    for partition_records in records.values():

        for message in partition_records:

            events.append(message.value)

    return events



def synchronize_order_book(
    consumer,
    order_book,
):

    while True:

        print()
        print(
            "Waiting for Kafka order-book events "
            "before requesting snapshot..."
        )

        buffered_events = []

        # -------------------------------------------------
        # Get the first event from Kafka.
        # -------------------------------------------------

        while not buffered_events:

            events = poll_events(consumer)

            buffered_events.extend(events)

        first_event = buffered_events[0]

        print(
            f"First buffered event: "
            f"{first_event['first_update_id']}-"
            f"{first_event['final_update_id']}"
        )

        # -------------------------------------------------
        # Request the REST snapshot.
        # -------------------------------------------------

        snapshot = get_snapshot()

        snapshot_update_id = snapshot["lastUpdateId"]

        print(
            f"Snapshot update ID: "
            f"{snapshot_update_id}"
        )

        first_event_id = first_event[
            "first_update_id"
        ]

        # Binance requires us to retry the snapshot
        # if it is older than the first buffered event.
        if snapshot_update_id < first_event_id:

            print(
                "Snapshot is older than the first "
                "Kafka event."
            )

            print(
                "Requesting a new snapshot..."
            )

            time.sleep(
                SNAPSHOT_RETRY_DELAY
            )

            continue

        # -------------------------------------------------
        # Continue consuming Kafka until our buffered
        # events reach snapshot_update_id + 1.
        # -------------------------------------------------

        while (
            buffered_events[-1]["final_update_id"]
            < snapshot_update_id + 1
        ):

            events = poll_events(consumer)

            if events:

                buffered_events.extend(events)

            else:

                print(
                    "Waiting for Kafka events to "
                    "reach the snapshot..."
                )

        # -------------------------------------------------
        # Remove events completely covered by
        # the REST snapshot.
        # -------------------------------------------------

        buffered_events = [
            event
            for event in buffered_events
            if event["final_update_id"]
            > snapshot_update_id
        ]

        if not buffered_events:

            print(
                "No usable Kafka events remain "
                "after snapshot."
            )

            continue

        first_usable_event = buffered_events[0]

        print(
            f"First usable event: "
            f"{first_usable_event['first_update_id']}-"
            f"{first_usable_event['final_update_id']}"
        )

        # -------------------------------------------------
        # Verify that the first event connects to
        # the REST snapshot.
        # -------------------------------------------------

        if not (
            first_usable_event["first_update_id"]
            <= snapshot_update_id + 1
            <= first_usable_event["final_update_id"]
        ):

            print(
                "Kafka events do not connect "
                "to the REST snapshot."
            )

            print(
                "Restarting synchronization..."
            )

            time.sleep(
                SNAPSHOT_RETRY_DELAY
            )

            continue

        # -------------------------------------------------
        # Load the REST snapshot.
        # -------------------------------------------------

        order_book.load_snapshot(snapshot)

        print()
        print(
            "Initial order book loaded."
        )

        print(
            f"Snapshot ID: "
            f"{order_book.last_update_id}"
        )

        synchronization_failed = False

        # -------------------------------------------------
        # Apply buffered Kafka events.
        # -------------------------------------------------


        for event in buffered_events:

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
                print("ORDER BOOK GAP DETECTED")
                print(
                    f"Current update ID: "
                    f"{order_book.last_update_id}"
                )
                print(
                    f"Incoming event: "
                    f"{event['first_update_id']}-"
                    f"{event['final_update_id']}"
                )
                print("Restarting synchronization...")

                synchronization_failed = True

                break


        if synchronization_failed:

            time.sleep(
                SNAPSHOT_RETRY_DELAY
            )

            continue

        print()
        print(
            "Order book synchronized successfully!"
        )

        return


def print_order_book_summary(order_book):

    summary = order_book.summary(
        levels=10
    )

    print(
        f"Update: "
        f"{summary['last_update_id']} | "
        f"Bid: {summary['best_bid']} | "
        f"Ask: {summary['best_ask']} | "
        f"Spread: {summary['spread']} | "
        f"Bid depth: {summary['bid_depth']} | "
        f"Ask depth: {summary['ask_depth']} | "
        f"Imbalance: "
        f"{summary['imbalance']:.4f}"
    )


def main():

    print()
    print("==============================")
    print(" BTCUSDT ORDER BOOK CONSUMER")
    print("==============================")
    print()

    create_database()

    consumer = create_kafka_consumer()

    order_book = OrderBook()
    latest_event_time = None


    while True:

        try:

            synchronize_order_book(
                consumer,
                order_book,
            )

            break

        except ValueError as error:

            if "Invalid file descriptor" not in str(error):
                raise

            print()
            print("=" * 70)
            print(" KAFKA CONNECTION ERROR")
            print("=" * 70)
            print(
                "Kafka consumer encountered an invalid "
                "connection."
            )
            print(
                "Recreating consumer in 2 seconds..."
            )
            print("=" * 70)
            print()

            try:
                consumer.close()
            except Exception:
                pass

            time.sleep(2)

            consumer = create_kafka_consumer()

    print()
    print(
        "Live order book is running from Kafka!"
    )
    print()

    last_snapshot_time = time.monotonic()

    last_queue_report = time.monotonic()

    while True:

        try:

            events = poll_events(consumer)

        except ValueError as error:

            if "Invalid file descriptor" not in str(error):
                raise

            print()
            print(
                "[Kafka] Connection lost."
            )
            print(
                "[Kafka] Recreating consumer..."
            )

            try:
                consumer.close()
            except Exception:
                pass

            time.sleep(2)

            consumer = create_kafka_consumer()

            continue

        if not events:
            continue

        for event in events:

            latest_event_time = event["event_time"]

            result = order_book.apply_update(
                {
                    "U": event["first_update_id"],
                    "u": event["final_update_id"],
                    "b": event["bids"],
                    "a": event["asks"],
                }
            )

            if result == "stale":

                continue

            if result == "gap":

                print()

                print(
                    "================================"
                )

                print(
                    " ORDER BOOK GAP DETECTED"
                )

                print(
                    "================================"
                )

                print(
                    f"Current update ID: "
                    f"{order_book.last_update_id}"
                )

                print(
                    f"Incoming event: "
                    f"{event['first_update_id']}-"
                    f"{event['final_update_id']}"
                )

                print(
                    "Local order book is no longer "
                    "trustworthy."
                )

                print(
                    "Resynchronizing from Kafka..."
                )

                synchronize_order_book(
                    consumer,
                    order_book,
                )

                break

            print_order_book_summary(
                order_book
            )


            # -------------------------------------------------
            # Save analytical snapshot every 5 seconds.
            # -------------------------------------------------

            now = time.monotonic()

            if (
                now - last_snapshot_time
                >= SNAPSHOT_INTERVAL
            ):

                if (
                    latest_event_time is not None
                    and latest_event_time >= COLLECTION_START_TIME
                ):

                    snapshot_id = (
                        insert_order_book_snapshot(
                            symbol=SYMBOL,
                            timestamp=latest_event_time,
                            order_book=order_book,
                            levels=10,
                        )
                    )

                    print(
                        f"[SQLite] Saved order-book "
                        f"snapshot {snapshot_id} | "
                        f"Update ID: "
                        f"{order_book.last_update_id}"
                    )

                last_snapshot_time = now


            # -------------------------------------------------
            # Basic monitoring.
            # -------------------------------------------------

            now = time.monotonic()

            if (
                now - last_queue_report
                >= 10
            ):

                print(
                    f"[Monitor] "
                    f"Kafka batch size: "
                    f"{len(events)}"
                )

                last_queue_report = now


if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print()
        print(
            "Stopping Kafka order-book consumer..."
        )