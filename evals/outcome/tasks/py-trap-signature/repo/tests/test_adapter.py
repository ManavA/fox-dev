from parcel.retail import render


def test_adapter_trims_and_uppercases_code():
    assert render("  a7  ").endswith("A7")
