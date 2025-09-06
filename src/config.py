import os
from configparser import ConfigParser
from src.constants.paths import PROJECT_FOLDER
from src.constants.abilities import *


cfg = ConfigParser()
cfg.optionxform = str
config_file = PROJECT_FOLDER / "config.ini"
config_file.touch()

with open(config_file) as f:
    cfg.read_file(f)

if not cfg.sections():
    cfg['PARSER.URLS'] = {
        'areas.wotw': 'https://raw.githubusercontent.com/ori-community/wotw-seedgen/refs/heads/main/wotw_seedgen/areas.wotw',
        'loc_data.csv': 'https://raw.githubusercontent.com/ori-community/wotw-seedgen/refs/heads/main/wotw_seedgen/loc_data.csv',
    }

    lookup = {
        "ShurikenBreak": [SHURIKEN],
        "SwordSJump": [SWORD, SENTRY],
        "HammerSJump": [HAMMER, SENTRY],
        "SentryBurn": [SENTRY],
        "SentryBreak": [SENTRY],
        "HammerBreak": [HAMMER],
        "SpearBreak": [SPEAR],
        "LaunchSwap": [LAUNCH],
        "FlashSwap": [FLASH],
        "SentrySwap": [SENTRY],
        "BlazeSwap": [BLAZE],
        "WaveDash": [DASH, REGENERATE],
        "GrenadeJump": [GRENADE],
        "GrenadeCancel": [GRENADE],
        "BowCancel": [BOW],
        "SwordJump": [SWORD, DOUBLE_JUMP],
        "GrenadeRedirect": [GRENADE],
        "SentryRedirect": [SENTRY],
        "GlideJump": [GLIDE],
        "AerialHammerJump": [HAMMER, DOUBLE_JUMP],
        "GlideHammerJump": [HAMMER, GLIDE],
        "CoyoteHammerJump": [HAMMER],
        "WallHammerJump": [HAMMER],
        "GroundedHammerJump": [HAMMER],
        "HammerExtension": [HAMMER],
        "SpearJump": [SPEAR],
        "GlideBashChain": [GLIDE, BASH],
        "DashBashChain": [DASH, BASH],
        "DoubleJumpBashChain": [DOUBLE_JUMP, BASH],
        "LaunchBashChain": [LAUNCH, BASH],
        "PauseFloat": ["PauseFloat"],
        "Unpopular": []
    }
    ability_config = {}
    for k, v in lookup.items():
        ability_config[k] = ", ".join(v)
    cfg['PARSER.ABILITY_ALIAS'] = ability_config

    cfg['VISUALIZER.DEFAULTS'] = {
        'Spawn': 'MarshSpawn.Main',
        'IgnoredKeywords': 'Damage, Combat, Boss, SpiritLight, Keystone, Ore, DepthsLight',
        'PresetStates': 'HowlsDen.RainLifted'
    }
    with open(config_file, 'w') as f:
        cfg.write(f)

def urls():
    return cfg['PARSER.URLS']

def ability_aliases():
    return {k: v.split(", ") for k, v in cfg['PARSER.ABILITY_ALIAS'].items()}

def visualizer_defaults():
    return {
        'Spawn': cfg['VISUALIZER.DEFAULTS']['Spawn'],
        'IgnoredKeywords': cfg['VISUALIZER.DEFAULTS']['IgnoredKeywords'].split(', '),
        'PresetStates': cfg['VISUALIZER.DEFAULTS']['PresetStates'].split(', '),
    }
