import pytest

from mcp_practice.tools import call_tool


def test_calculator_arithmetic():
    assert call_tool("calculator", {"expression": "2 + 3 * 4"})["result"] == 14.0
    assert call_tool("calculator", {"expression": "(10 - 4) / 3"})["result"] == 2.0

def test_calculator_rejects_injection():
    for bad in ["__import__('os')", "1; import os", "open('/etc/passwd')", "a + 1"]:
        with pytest.raises(ValueError):
            call_tool("calculator", {"expression": bad})

def test_text_stats():
    r = call_tool("text_stats", {"text": "Rust is fast. Rust is safe!"})
    assert r["words"] == 6 and r["sentences"] == 2 and r["unique_words"] == 4

def test_unit_convert_and_validation():
    assert call_tool("unit_convert", {"value": 1, "from": "km", "to": "m"})["result"] == 1000.0
    assert call_tool("unit_convert", {"value": 100, "from": "c", "to": "f"})["result"] == 212.0
    with pytest.raises(ValueError):
        call_tool("unit_convert", {"value": 1, "from": "km", "to": "kg"})
    with pytest.raises(ValueError):
        call_tool("unit_convert", {"value": "x", "from": "km", "to": "m"})
