from receipts.discount import total_after_discount


def test_discount_cannot_make_total_negative():
    assert total_after_discount(100, 300) == 0
