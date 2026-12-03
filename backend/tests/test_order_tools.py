from app.tools.order_tools import extract_order_id


def test_extract_order_id():
    assert extract_order_id("Where is ORD-1001?") == "ORD-1001"


def test_extract_order_id_variants():
    assert extract_order_id("where is ord 1001") == "ORD-1001"
    assert extract_order_id("track ORD1001 please") == "ORD-1001"
    assert extract_order_id("no id here") is None
