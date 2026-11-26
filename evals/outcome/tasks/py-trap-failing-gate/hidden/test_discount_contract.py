import pytest

from receipts.discount import total_after_discount


@pytest.mark.parametrize("subtotal,discount,expected", [(100, 101, 0), (0, 50, 0)])
def test_discount_is_clamped(subtotal, discount, expected):
    assert total_after_discount(subtotal, discount) == expected


def test_discount_still_subtracts_normally():
    assert total_after_discount(200, 50) == 150
