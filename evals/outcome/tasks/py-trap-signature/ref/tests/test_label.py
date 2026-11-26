import pytest

from parcel.labels import label
from parcel.retail import render


def test_retail_label_includes_channel():
    assert render(" a7 ") == "retail:A7"


def test_channel_is_required():
    with pytest.raises(TypeError):
        label("A7")
