import pytest

from src.transformer.locations_trimmer import trim_locations_in_data


@pytest.fixture
def input_lines():
    return [
        "NodeIdentifier             , Zone              , PickupType    , PickupDetails , UberGroupName         , UberGroup , UberIdName        , UberId    , UberStateValue, X     , Y         , MapX      , MapY      ",
        "MarshSpawn.RockHC          , Inkwater Marsh    , Resource      , Life          , swampStateGroup       , 21786     , healthContainerA  , 60210     ,               , -958.6, -4313.2   , -958.6199 , -4312.245 ",
        "MarshSpawn.FirstPickupEX   , Inkwater Marsh    , SpiritLight   , 50            , swampStateGroup       , 21786     , smallExpA         , 49485     ,               , -764.1, -4313.4   , -764.07   , -4313.3604",
        "GladesTown.HandToHandPouch , Wellspring Glades , Quest         , Pouch         , questUberStateGroup   , 14019     , tradeSequenceQuest, 26318     , 2             , -282  , -4155     , -285.9    , -4153.8   "
    ]

def test_trim_locations_in_data(input_lines):
    trimmed = trim_locations_in_data(input_lines)

    expected = [
        "NodeIdentifier,MapX,MapY,UberGroup|UberId=UberStateValue",
        "MarshSpawn.RockHC,-958.6199,-4312.245,21786|60210=1",
        "MarshSpawn.FirstPickupEX,-764.07,-4313.3604,21786|49485=1",
        "GladesTown.HandToHandPouch,-285.9,-4153.8,14019|26318=2"
    ]

    assert trimmed == expected
