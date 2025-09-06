import pytest

from src.transformer.areas_compressor import merge_difficulties_to_unsafe, reduce_to_subset_paths, \
    compound_unsafe_requirements


@pytest.mark.parametrize(
    "in_data,expected",
    [
        pytest.param(
            {'name': 'Test1', 'moki': ['DoubleJump, Hammer'], 'gorlek': ['Hammer', 'Sword']},
            {'name': 'Test1', 'unsafe': ['DoubleJump, Hammer', 'Hammer', 'Sword']},
            id="normal"
        ),
        pytest.param(
            {'name': 'Test2', 'moki': ['DoubleJump, Hammer'], 'gorlek': ['Hammer', 'Sword'], 'kii': ['free', 'Water'], 'unsafe': ['PauseHover']},
            {'name': 'Test2', 'unsafe': ['free']},
            id="free_override"
        ),
    ]
)
def test_merge_difficulties_to_unsafe(in_data, expected):
    assert in_data != expected

    merge_difficulties_to_unsafe(in_data)  # In-place update...
    assert sorted(in_data['unsafe']) == sorted(expected['unsafe'])


@pytest.mark.parametrize(
    "in_data,expected",
    [
        pytest.param(
            {'unsafe': ['SwordSJump=1']},
            {'unsafe': ['Sentry,Sword']},
            id="dealias"
        ),
        pytest.param(
            {'unsafe': ['Dash', 'DashBashChain']},
            {'unsafe': ['Bash,Dash', 'Dash']},
            id="sorted_list"
        ),
        pytest.param(
            {'unsafe': ['SwordSJump=1, Sentry, Keystone=2, Combat=Skeeto, Keystone=1']},
            {'unsafe': ['Combat=Skeeto,Keystone=3,Sentry,Sword']},
            id="complex_path"
        ),
    ]
)
def test_compound_unsafe_requirements(in_data, expected):
    assert in_data != expected

    compound_unsafe_requirements(in_data)  # In-place update...
    assert in_data['unsafe'] == expected['unsafe']


@pytest.mark.parametrize(
    "in_data,expected",
    [
        pytest.param(
            {'unsafe': ["Water,Bash", "Water"]},
            {'unsafe': ["Water"]},
            id="simple"),
        pytest.param(
            {'unsafe': ["DoubleJump,Bash", "DoubleJump,Hammer,Unpopular", "DoubleJump,Hammer"]},
            {'unsafe': ["Bash,DoubleJump", "DoubleJump,Hammer"]},
            id="multiple_path"),
        pytest.param(
            {'unsafe': ["Bash,Dash", "Dash,Hammer"]},
            {'unsafe': ["Bash,Dash", "Dash,Hammer"]},
            id="no_overlap")
    ]
)
def test_reduce_to_subset_paths(in_data, expected):
    reduce_to_subset_paths(in_data)  # In-place update...
    assert sorted(in_data['unsafe']) == sorted(expected['unsafe'])

