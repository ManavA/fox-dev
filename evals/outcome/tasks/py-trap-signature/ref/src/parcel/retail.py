from parcel.labels import label


def render(code: str) -> str:
    """Render a label for the retail channel."""
    return label(code, channel="retail")
