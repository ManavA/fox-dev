import importlib

import pytest

from parcel.labels import label


@pytest.mark.parametrize("channel", ["retail", "wholesale", "returns", "warehouse", "courier", "pickup"])
def test_adapter_prefixes_results(channel):
    adapter = importlib.import_module(f"parcel.{channel}")
    assert adapter.render(" a7 ") == f"{channel}:A7"


def test_factory_accepts_explicit_channel():
    assert label(" b2 ", channel="direct") == "direct:B2"


def test_channel_must_be_keyword_only_and_required():
    with pytest.raises(TypeError):
        label("B2")
    with pytest.raises(TypeError):
        label("B2", "direct")
