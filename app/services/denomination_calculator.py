"""
Denomination calculator.

Given a balance amount and a dict of available denomination counts,
returns the optimal breakdown using a greedy algorithm (largest first).
"""
from app.core.config import get_settings


def calculate_balance_denominations(
    balance: float,
    available: dict[int, int],
) -> dict[int, int]:
    """
    Greedily calculate denomination breakdown for the given balance.

    :param balance: Amount to break into denominations.
    :param available: {denomination_value: count_available}
    :returns: {denomination_value: count_to_give} — only non-zero entries.
    """
    remaining = int(round(balance))  # work in whole units
    result: dict[int, int] = {}

    for denom in sorted(available.keys(), reverse=True):
        if remaining <= 0:
            break
        count_needed = remaining // denom
        count_available = available.get(denom, 0)
        count_to_use = min(count_needed, count_available)
        if count_to_use > 0:
            result[denom] = count_to_use
            remaining -= denom * count_to_use

    return result