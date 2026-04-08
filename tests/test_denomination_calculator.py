"""Unit tests for the denomination calculator utility."""
import pytest
from app.services.denomination_calculator import calculate_balance_denominations


class TestDenominationCalculator:
    def test_exact_500(self):
        available = {500: 5, 100: 5, 50: 5, 20: 5, 10: 5, 5: 5, 2: 5, 1: 5}
        result = calculate_balance_denominations(500, available)
        assert result == {500: 1}

    def test_change_390(self):
        available = {500: 2, 100: 5, 50: 5, 20: 5, 10: 5, 5: 5, 2: 5, 1: 5}
        result = calculate_balance_denominations(390, available)
        total = sum(k * v for k, v in result.items())
        assert total == 390

    def test_zero_balance(self):
        available = {500: 5, 100: 5}
        result = calculate_balance_denominations(0, available)
        assert result == {}

    def test_limited_denominations(self):
        # Only have 1× ₹100 and lots of ₹10
        available = {100: 1, 10: 20}
        result = calculate_balance_denominations(150, available)
        assert result.get(100, 0) == 1
        assert result.get(10, 0) == 5
        total = sum(k * v for k, v in result.items())
        assert total == 150

    def test_no_available_denominations(self):
        available = {500: 0, 100: 0}
        result = calculate_balance_denominations(200, available)
        assert result == {}

    def test_exact_change_with_mixed_denoms(self):
        available = {500: 1, 100: 2, 50: 3, 20: 5, 10: 10, 5: 10, 2: 10, 1: 10}
        result = calculate_balance_denominations(643, available)
        total = sum(k * v for k, v in result.items())
        assert total == 643

    def test_greedy_uses_largest_first(self):
        available = {50: 10, 20: 10, 10: 10, 5: 10}
        result = calculate_balance_denominations(50, available)
        assert result.get(50, 0) == 1
        # Should not use smaller denominations when 50 is available
        assert 20 not in result or result[20] == 0

    def test_single_denomination(self):
        available = {1: 1000}
        result = calculate_balance_denominations(37, available)
        assert result == {1: 37}