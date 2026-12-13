"""Synthetic packing calculator for testing code coverage."""


def boxes(items, capacity):
    """Return the number of boxes needed, including a partial final box."""
    if capacity <= 0:
        raise ValueError("capacity must be positive")
    if items < 0:
        raise ValueError("items must be nonnegative")
    full, extra = divmod(items, capacity)
    return full + int(extra > 0)


def pack(weights, limit):
    """Group items in arrival order without exceeding a box's weight limit."""
    if limit <= 0:
        raise ValueError("weight limit must be positive")
    result = []
    current = []
    used = 0
    for weight in weights:
        if not 0 < weight <= limit:
            raise ValueError("invalid weight")
        if used + weight > limit:
            result.append(current)
            current = []
            used = 0
        current.append(weight)
        used += weight
    if current:
        result.append(current)
    return result
