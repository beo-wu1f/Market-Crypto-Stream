import json
from dataclasses import dataclass, asdict


@dataclass
class MarketEvent:
    event_type: str
    event_time: int
    symbol: str
    trade_id: int
    price: str
    quantity: str
    trade_time: int
    buyer_is_maker: bool

    def to_json(self):
        return json.dumps(asdict(self))

@dataclass
class OrderBookEvent:
    event_type: str
    event_time: int
    symbol: str
    first_update_id: int
    final_update_id: int
    bids: list
    asks: list

    def to_json(self):
        return json.dumps(asdict(self))