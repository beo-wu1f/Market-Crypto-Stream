import json

import websocket
from kafka import KafkaProducer

from models import OrderBookEvent


BINANCE_URL = "wss://stream.binance.com:9443/ws/btcusdt@depth"
KAFKA_TOPIC = "crypto-orderbook"

DEBUG_DROP_EVENT = False
DEBUG_DROP_AFTER = 50

message_count = 0


producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
)


def on_open(ws):
    print("Connected to Binance Order Book WebSocket")
    print("Streaming BTCUSDT order book → Kafka")
    print()


def on_message(ws, message):

    global message_count

    message_count += 1


    data = json.loads(message)

    event = OrderBookEvent(
        event_type=data["e"],
        event_time=data["E"],
        symbol=data["s"],
        first_update_id=data["U"],
        final_update_id=data["u"],
        bids=data["b"],
        asks=data["a"],
    )

    event_json = json.loads(event.to_json())

    if (
        DEBUG_DROP_EVENT
        and message_count == DEBUG_DROP_AFTER
    ):
        print()
        print("=" * 70)
        print("⚠️ DEBUG: DELIBERATELY DROPPING ORDER-BOOK EVENT")
        print("=" * 70)
        print(
            f"Message number: {message_count}"
        )
        print(
            f"Update range: "
            f"{event.first_update_id}-"
            f"{event.final_update_id}"
        )
        print("=" * 70)
        print()

        return

    producer.send(
        KAFKA_TOPIC,
        value=event_json,
    )

    print(
        f"Sent → {event.symbol} | "
        f"Update: {event.first_update_id}-{event.final_update_id} | "
        f"Bids: {len(event.bids)} | "
        f"Asks: {len(event.asks)}"
    )


def on_error(ws, error):
    print("WebSocket error:", error)


def on_close(ws, close_status_code, close_msg):
    print("WebSocket connection closed")
    producer.close()


ws = websocket.WebSocketApp(
    BINANCE_URL,
    on_open=on_open,
    on_message=on_message,
    on_error=on_error,
    on_close=on_close,
)

ws.run_forever()