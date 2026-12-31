"""Offline synthetic SRE arithmetic; no monitoring services or production traffic."""
from fractions import Fraction

def success(good, total):
    if not 0 <= good <= total:
        raise ValueError("invalid event counts")
    return None if total == 0 else Fraction(good, total)

def budget(target, eligible):
    return eligible * (1 - target)

def burn(bad, total, target):
    if not 0 <= bad <= total or not 0 <= target < 1:
        raise ValueError("invalid counts or objective")
    return None if total == 0 else Fraction(bad, total) / (1 - target)

def time_allowance_minutes(days, target):
    return days * 24 * 60 * (1 - target)

def pair_alert(short, long, threshold):
    return short is not None and long is not None and short > threshold and long > threshold

def serial_independent_success(a, b):
    return a * b

if __name__ == "__main__":
    target = Fraction(999, 1000)
    assert budget(target, 1_000_000) == 1000
    assert success(999_000, 1_000_000) == target
    assert success(998_999, 1_000_000) < target
    assert success(0, 0) is None
    assert success(990 + 9, 1000 + 10) == Fraction(999, 1010)
    assert success(990 + 9, 1000 + 10) != (success(990, 1000) + success(9, 10))/2
    print("PASS: event-budget, boundaries, no-data and weighted aggregation (6)")
    assert burn(10, 1000, target) == 10
    assert burn(20, 1000, target) == 20
    assert burn(0, 0, target) is None
    assert Fraction(30*24, 20) == 36
    assert time_allowance_minutes(30, target) == Fraction(216, 5)
    assert time_allowance_minutes(31, target) == Fraction(1116, 25)
    print("PASS: burn rates and time-based allowance (6)")
    threshold = Fraction(72, 5)  # 14.4
    assert pair_alert(20, 15, threshold)
    assert not pair_alert(20, 10, threshold)
    assert not pair_alert(5, 20, threshold)
    assert not pair_alert(None, 20, threshold)
    assert not pair_alert(threshold, threshold, threshold)
    print("PASS: illustrative multi-window alert (5)")
    assert serial_independent_success(target, target) == Fraction(998001, 1000000)
    assert Fraction(10, 60)*30 == 5
    print("PASS: independent dependency model and toil arithmetic (2)")
