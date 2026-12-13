"""Generate printable labels for the sample boxes."""


def labels(count):
    if count < 0:
        raise ValueError("label count must be nonnegative")
    if count == 0:
        return []
    width = len(str(count))
    return [f"Box {i:0{width}} of {count}" for i in range(1, count + 1)]
