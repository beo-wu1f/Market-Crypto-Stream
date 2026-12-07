
import json

from kafka import KafkaConsumer

from database import create_database, insert_trade
from collection_config import COLLECTION_START_TIME


create_database()


consumer = KafkaConsumer(
    "crypto-trades",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="latest",
    enable_auto_commit=False,
    group_id="crypto-database",
    value_deserializer=lambda value: json.loads(
        value.decode("utf-8")
    ),
)


print("Database consumer started.")
print("Saving trades from 1:30 AM IST onward...")
print()


try:
    for message in consumer:

        event = message.value

        # Ignore trades from before this collection run.
        if event["trade_time"] < COLLECTION_START_TIME:
            consumer.commit()
            continue

        # Persist the trade before acknowledging the Kafka message.
        insert_trade(event)

        consumer.commit()

        print(
            f"Saved -> "
            f"{event['symbol']} | "
            f"Trade ID: {event['trade_id']} | "
            f"Price: {event['price']}"
        )

except KeyboardInterrupt:
    print("\nDatabase consumer stopped.")

finally:
    consumer.close()
