from receipts.currency import currency_symbol


def test_gbp_symbol():
    assert currency_symbol("GBP") == "£"
