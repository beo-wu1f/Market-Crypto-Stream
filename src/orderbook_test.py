import websocket


BINANCE_URL = "wss://stream.binance.com:9443/ws/btcusdt@depth"


def on_open(ws):
    print("Connected to Binance Order Book WebSocket")
    print("Listening for BTCUSDT order-book updates...\n")


def on_message(ws, message):
    print(message)


def on_error(ws, error):
    print("WebSocket error:", error)


def on_close(ws, close_status_code, close_msg):
    print("WebSocket connection closed")


ws = websocket.WebSocketApp(
    BINANCE_URL,
    on_open=on_open,
    on_message=on_message,
    on_error=on_error,
    on_close=on_close,
)

ws.run_forever()