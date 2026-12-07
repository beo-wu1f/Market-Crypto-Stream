
import json

from kafka import KafkaConsumer


consumer = KafkaConsumer(
    "crypto-trades",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="latest",
    enable_auto_commit=True,
    group_id="crypto-display",
    value_deserializer=lambda value: json.loads(
        value.decode("utf-8")
    ),
)


print("Display consumer started. Waiting for trades...\n")


try:
    for message in consumer:

        event = message.value

        print(
            f"{event['symbol']:8} | "
            f"${event['price']:>15} | "
            f"Qty: {event['quantity']:>12} | "
            f"Trade ID: {event['trade_id']} | "
            f"Maker: {event['buyer_is_maker']}"
        )

except KeyboardInterrupt:
    print("\nDisplay consumer stopped.")

finally:
    consumer.close()
