import json

from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
)

message = {
    "test": "hello kafka",
    "source": "python",
}

producer.send("crypto-trades", value=message)
producer.flush()

print("Message sent to Kafka:")
print(message)