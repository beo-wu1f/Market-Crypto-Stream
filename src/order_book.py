from decimal import Decimal


class OrderBook:
    def __init__(self):
        self.bids = {}
        self.asks = {}

        self.last_update_id = None

    def load_snapshot(self, snapshot):
        """
        Load a complete Binance order-book snapshot.
        """

        self.bids = {
            Decimal(price): Decimal(quantity)
            for price, quantity in snapshot["bids"]
        }

        self.asks = {
            Decimal(price): Decimal(quantity)
            for price, quantity in snapshot["asks"]
        }

        self.last_update_id = snapshot["lastUpdateId"]

    def apply_update(self, event):
        """
        Apply one Binance diff-depth update.

        Returns:
            "stale"   - event is already covered by our book
            "applied" - event was successfully applied
            "gap"     - one or more updates are missing
        """

        first_update_id = event["U"]
        final_update_id = event["u"]

        # This event is older than our current state.
        if final_update_id <= self.last_update_id:
            return "stale"

        # There is a gap between our current state
        # and the incoming event.
        if first_update_id > self.last_update_id + 1:
            return "gap"

        # Apply bid changes.
        self._apply_side(
            self.bids,
            event["b"],
        )

        # Apply ask changes.
        self._apply_side(
            self.asks,
            event["a"],
        )

        self.last_update_id = final_update_id

        return "applied"

    @staticmethod
    def _apply_side(book, updates):
        """
        Apply price-level changes to one side
        of the order book.
        """

        for price, quantity in updates:

            price = Decimal(price)
            quantity = Decimal(quantity)

            # Binance uses quantity = 0 to remove
            # a price level from the book.
            if quantity == 0:
                book.pop(price, None)

            else:
                book[price] = quantity

    def best_bid(self):
        """
        Return the highest bid price.
        """

        if not self.bids:
            return None

        return max(self.bids)

    def best_ask(self):
        """
        Return the lowest ask price.
        """

        if not self.asks:
            return None

        return min(self.asks)

    def mid_price(self):
        """
        Calculate the midpoint between the
        best bid and best ask.
        """

        best_bid = self.best_bid()
        best_ask = self.best_ask()

        if best_bid is None or best_ask is None:
            return None

        return (best_bid + best_ask) / Decimal("2")

    def spread(self):
        """
        Calculate the bid-ask spread.
        """

        best_bid = self.best_bid()
        best_ask = self.best_ask()

        if best_bid is None or best_ask is None:
            return None

        return best_ask - best_bid

    def top_bids(self, levels=10):
        """
        Return the highest N bid levels.

        Each item is:
            (price, quantity)
        """

        return sorted(
            self.bids.items(),
            key=lambda item: item[0],
            reverse=True,
        )[:levels]

    def top_asks(self, levels=10):
        """
        Return the lowest N ask levels.

        Each item is:
            (price, quantity)
        """

        return sorted(
            self.asks.items(),
            key=lambda item: item[0],
        )[:levels]

    def bid_depth(self, levels=10):
        """
        Calculate total quantity across
        the top N bid levels.
        """

        return sum(
            quantity
            for _, quantity in self.top_bids(levels)
        )

    def ask_depth(self, levels=10):
        """
        Calculate total quantity across
        the top N ask levels.
        """

        return sum(
            quantity
            for _, quantity in self.top_asks(levels)
        )

    def imbalance(self, levels=10):
        """
        Calculate order-book imbalance across
        the top N levels.

        Range:
            -1 = entirely ask-side
             0 = balanced
            +1 = entirely bid-side
        """

        bid_depth = self.bid_depth(levels)
        ask_depth = self.ask_depth(levels)

        total_depth = bid_depth + ask_depth

        if total_depth == 0:
            return Decimal("0")

        return (
            (bid_depth - ask_depth)
            / total_depth
        )

    def summary(self, levels=10):
        """
        Return the main analytical properties
        of the current order book.
        """

        return {
            "last_update_id": self.last_update_id,
            "best_bid": self.best_bid(),
            "best_ask": self.best_ask(),
            "mid_price": self.mid_price(),
            "spread": self.spread(),
            "bid_depth": self.bid_depth(levels),
            "ask_depth": self.ask_depth(levels),
            "imbalance": self.imbalance(levels),
        }