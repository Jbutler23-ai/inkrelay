"""A small reference merge with one ordered register per rectangle."""

from copy import deepcopy

MAX_OPERATIONS = 10_000


class MergeError(ValueError):
    pass


def _identifier(value):
    return (isinstance(value, str) and 1 <= len(value) <= 64
            and value.isascii() and all(c.isalnum() or c == "_" for c in value))


def _validate(operation):
    if not isinstance(operation, dict) or set(operation) != {"actor", "clock", "shape", "value"}:
        raise MergeError("Each operation needs actor, clock, shape and value")
    if not _identifier(operation["actor"]) or not _identifier(operation["shape"]):
        raise MergeError("Actor and shape identifiers must use ASCII letters, digits or underscores")
    clock = operation["clock"]
    if type(clock) is not int or not 1 <= clock <= 2**63 - 1:
        raise MergeError("Clock must be a positive integer below 2**63")
    value = operation["value"]
    if value is None:
        return
    if not isinstance(value, dict) or set(value) != {"x", "y", "width", "height"}:
        raise MergeError("Rectangle values need x, y, width and height")
    if any(type(item) is not int or abs(item) > 1_000_000 for item in value.values()):
        raise MergeError("Rectangle coordinates and sizes must be bounded integers")
    if value["width"] <= 0 or value["height"] <= 0:
        raise MergeError("Rectangle sizes must be positive")


def merge_logs(*logs):
    """Union operation logs, reject conflicting IDs, then order by clock and actor."""
    if any(not isinstance(log, list) for log in logs):
        raise MergeError("Each operation log must be a list")
    merged = {}
    for log in logs:
        for operation in log:
            _validate(operation)
            key = (operation["clock"], operation["actor"])
            if key in merged and merged[key] != operation:
                raise MergeError(f"Conflicting operation ID {key!r}")
            if key not in merged:
                if len(merged) == MAX_OPERATIONS:
                    raise MergeError("The starter accepts at most 10000 distinct operations")
                merged[key] = deepcopy(operation)
    return [merged[key] for key in sorted(merged)]


def materialize(log):
    """Read visible rectangles without dropping deletion operations from the log."""
    latest = {}
    for operation in merge_logs(log):
        latest[operation["shape"]] = operation["value"]
    return {name: latest[name] for name in sorted(latest) if latest[name] is not None}
