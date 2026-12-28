"""Deterministic bidding strategy for the BotArena sealed-bid delivery duel.

Rules implemented:
- 30 delivery orders; each needs 1-5 capacity units.
- Each bot starts with 24 capacity units.
- A valid bid is strictly above the cost of 3 points per capacity unit,
  not above the order's price ceiling, and only made when enough
  capacity remains. The lowest valid bid wins.

The strategy uses no randomness, clock, or external state: the same
(order, state) input always produces the same bid.
"""

COST_PER_UNIT = 3.0
TOTAL_ORDERS = 30
STARTING_CAPACITY = 24


def choose_bid(order, state):
    """Return a bid in points, or None to pass on this order.

    order: mapping with "units" (1-5) and "ceiling" (8-28 points).
    state: mapping with "capacity_left" and "order_index" (0-based,
           0..29). Missing state values default to a fresh duel.
    """
    units = int(order["units"])
    ceiling = float(order["ceiling"])
    capacity_left = int(state.get("capacity_left", STARTING_CAPACITY))
    order_index = int(state.get("order_index", 0))

    # Hard rule checks: never bid without capacity, and never bid when
    # the ceiling leaves no room above cost.
    if units <= 0 or units > capacity_left:
        return None
    cost = COST_PER_UNIT * units
    if ceiling <= cost:
        return None

    # Profit available per capacity unit if we bid at the ceiling.
    headroom_per_unit = (ceiling - cost) / units
    orders_left = max(1, TOTAL_ORDERS - order_index)
    progress = order_index / TOTAL_ORDERS

    # Capacity is the scarce resource (24 units for ~90 units of demand),
    # so early on we only spend it on orders with good profit density.
    # The bar falls as the duel progresses: unused capacity at the end
    # is worth nothing. If capacity is plentiful relative to the orders
    # remaining, the bar falls further.
    min_headroom = 1.20 - 0.85 * progress          # 1.20 early -> 0.35 late
    if capacity_left >= 2 * orders_left:
        min_headroom *= 0.4
    elif capacity_left >= orders_left:
        min_headroom *= 0.7
    if headroom_per_unit < min_headroom:
        return None

    # Bid partway into the headroom: low enough to win against a rival
    # bidding near the ceiling, high enough to keep a real margin.
    # Later in the duel we shade lower, because winning something beats
    # finishing with idle capacity. Exceptional orders (very high
    # headroom per unit) get a slightly higher share, since the margin
    # is worth more than the small loss in win probability.
    share = 0.48 - 0.20 * progress                 # 0.48 early -> 0.28 late
    if headroom_per_unit >= 3.0:
        share += 0.07
    if capacity_left >= orders_left:
        share -= 0.08
    share = min(0.60, max(0.15, share))

    bid = cost + (ceiling - cost) * share
    bid = round(bid, 2)

    # Rounding must never break the rules.
    if bid <= cost:
        bid = round(cost + 0.01, 2)
    if bid > ceiling:
        bid = ceiling
    if bid <= cost:  # ceiling was within a cent of cost; pass instead
        return None
    return bid


if __name__ == "__main__":
    # Determinism and rule-compliance self-check over the full input grid.
    for units in range(1, 6):
        for ceiling in range(8, 29):
            for capacity in range(0, 25):
                for index in range(30):
                    order = {"units": units, "ceiling": ceiling}
                    state = {"capacity_left": capacity, "order_index": index}
                    first = choose_bid(order, state)
                    assert first == choose_bid(order, state), "not deterministic"
                    if first is not None:
                        assert units <= capacity
                        assert COST_PER_UNIT * units < first <= ceiling
    print("all checks passed")
