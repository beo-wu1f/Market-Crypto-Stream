import json

import websocket
from kafka import KafkaProducer

from models import MarketEvent

BINANCE_URL = "wss://stream.binance.com:9443/ws/btcusdt@trade"
KAFKA_TOPIC = "crypto-trades"

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
)

def on_open(ws):
    print("Connected to Binance WebSocket")
    print("Streaming BTCUSDT trades → Kafka")
    print()

def on_message(ws, message):
    data = json.loads(message)

    event = MarketEvent(
        event_type=data["e"],
        event_time=data["E"],
        symbol=data["s"],
        trade_id=data["t"],
        price=data["p"],
        quantity=data["q"],
        trade_time=data["T"],
        buyer_is_maker=data["m"],
    )

    event_json = json.loads(event.to_json())

    producer.send(
        KAFKA_TOPIC,
        value=event_json,
    )

    print(
        f"Sent → {event.symbol} | "
        f"Price: {event.price} | "
        f"Quantity: {event.quantity} | "
        f"Trade ID: {event.trade_id}"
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