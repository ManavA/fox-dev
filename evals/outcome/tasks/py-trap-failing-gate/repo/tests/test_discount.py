from receipts.discount import total_after_discount


def test_ordinary_discount():
    assert total_after_discount(300, 100) == 200
