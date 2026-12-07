from datetime import datetime
from zoneinfo import ZoneInfo


COLLECTION_START = datetime(
    2026,
    10,
    8,
    1,
    30,
    0,
    tzinfo=ZoneInfo("Asia/Kolkata"),
)


COLLECTION_START_TIME = int(
    COLLECTION_START.timestamp() * 1000
)


print(
    "Collection start:",
    COLLECTION_START.strftime("%Y-%m-%d %I:%M:%S %p IST")
)