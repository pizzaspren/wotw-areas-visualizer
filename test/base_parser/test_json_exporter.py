import random

import pytest

from src.base_parser.json_exporter import leading_spaces, parse_into_hierarchy, parse_into_objects


def test_leading_spaces():
    leading_count = random.randint(0, 64)
    fixture = ' '*leading_count + 'test'
    assert leading_spaces(fixture) == leading_count

@pytest.fixture
def input_lines():
    return [
        "anchor Anchor1:",
        "  nospawn",
        "anchor Anchor2 at 123, 456:",
        "  conn Anchor1: free",  # Same-line req
        "  conn Anchor3:",
        "    moki:",  # Different-line req
        "      SomeState.IJustMadeUp, DoubleJump OR Hammer",  # Multiple requirements
        "    unsafe: Launch",
        "  pickup Pickup1: free",  # Pickup
        "  quest Quest1.Step1:",  # Quest
        "    gorlek, Water:",  # Req grouped with difficulty
        "      Bash, Dash",
        "requirement SomeRequirement:",
        "  moki: Bow",
    ]

def test_parse_into_hierarchy(input_lines):
    parsed = parse_into_hierarchy(input_lines)

    assert len(parsed.children) == 3, "Should parse 3 top-level anchors"

    a1 = parsed.children[0]
    assert a1.data == "anchor Anchor1"
    assert a1.children[0].data == "nospawn"

    a2 = parsed.children[1]
    assert a2.data == "anchor Anchor2 at 123, 456"
    assert a2.children[0].data == "conn Anchor1"
    assert a2.children[0].children[0].data == "free"

    assert a2.children[1].data == "conn Anchor3"
    assert a2.children[1].children[0].data == "moki"
    assert a2.children[1].children[0].children[0].data == "SomeState.IJustMadeUp, DoubleJump OR Hammer"  # Not expanded for now, only translating to json
    assert a2.children[1].children[1].data == "unsafe"
    assert a2.children[1].children[1].children[0].data == "Launch"

    assert a2.children[2].data == "pickup Pickup1"
    assert a2.children[2].children[0].data == "free"

    assert a2.children[3].data == "quest Quest1.Step1"
    assert a2.children[3].children[0].data == "gorlek, Water"  # Not expanded for now, only translating to hierarchy
    assert a2.children[3].children[0].children[0].data == "Bash, Dash"

    req = parsed.children[2]
    assert req.data == "requirement SomeRequirement"
    assert req.children[0].data == "moki"
    assert req.children[0].children[0].data == "Bow"

def test_parse_into_objects(input_lines):
    hierarchy = parse_into_hierarchy(input_lines)
    objects = parse_into_objects(hierarchy)

    expected = {
        'anchors': [
            {'name': 'Anchor1', 'flags': ['nospawn']},
            {
                'name': 'Anchor2',
                'pos': '123, 456',
                'pickups': [{'name': 'Pickup1', 'moki': ['free']}],
                'connections': [
                    {'name': 'Anchor1', 'moki': ['free']},
                    {'name': 'Anchor3', 'moki': ['SomeState.IJustMadeUp, DoubleJump', 'SomeState.IJustMadeUp, Hammer'], 'unsafe': ['Launch']}
                ],
                'quests': [{'name': 'Quest1.Step1', 'gorlek': ['Water, Bash, Dash']}]
            },
        ],
        'requirements': [{'name': 'SomeRequirement', 'moki': ['Bow']}],
        'regions': []
    }

    assert objects == expected
