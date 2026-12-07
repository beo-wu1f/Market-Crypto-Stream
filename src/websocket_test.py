import json
import websocket
from models import MarketEvent


URL = "wss://stream.binance.com:9443/ws/btcusdt@trade"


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

    print(event.to_json())

    ws.close()
def on_error(ws, error):
    print("ERROR:", error)


def on_close(ws, close_status_code, close_msg):
    print("Connection closed")


def on_open(ws):
    print("Connected to Binance WebSocket")
    print("Listening for BTCUSDT trades...\n")


ws = websocket.WebSocketApp(
    URL,
    on_open=on_open,
    on_message=on_message,
    on_error=on_error,
    on_close=on_close,
)

ws.run_forever()