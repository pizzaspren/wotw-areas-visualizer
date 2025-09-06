import pytest

from src.transformer.compressed_flattener import flatten


@pytest.mark.parametrize(
    "in_data,expected",
    [
        pytest.param(
            {'anchors': [{'name': 'Anchor1', 'connections': [{'name': 'Anchor2', 'unsafe': ['Bow'], 'ignored': ['ignored']}]}]},
            {'anchors': [{'Anchor1': {'connections': {'Anchor2': ['Bow']}}}]},
            id="normal"
        ),
    ]
)
def test_flatten(in_data, expected):
    assert in_data != expected

    result = flatten(in_data)
    assert result == expected

