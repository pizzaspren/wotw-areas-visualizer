SWORD = "Sword"
HAMMER = "Hammer"
SHURIKEN = "Shuriken"
SPEAR = "Spear"
BLAZE = "Blaze"
BOW = "Bow"
FLASH = "Flash"
GRENADE = "Grenade"
SENTRY = "Sentry"
FLAP = "Flap"
LAUNCH = "Launch"
REGENERATE = "Regenerate"

DASH = "Dash"
BASH = "Bash"
WATER_DASH = "WaterDash"
BURROW = "Burrow"
GRAPPLE = "Grapple"
DOUBLE_JUMP = "DoubleJump"
GLIDE = "Glide"

CLEAN_WATER = "Water"

SHARD_TRIPLE_JUMP = "TripleJump"
SHARD_ULTRA_GRAPPLE = "UltraGrapple"

ALL = [SWORD, HAMMER, SHURIKEN, SPEAR, BLAZE, BOW, FLASH, GRENADE, SENTRY, REGENERATE, FLAP, LAUNCH, DASH, BASH, WATER_DASH, BURROW, GRAPPLE, DOUBLE_JUMP, GLIDE, CLEAN_WATER, SHARD_TRIPLE_JUMP, SHARD_ULTRA_GRAPPLE]

def can_break_wall(ability: str):
    return ability in [SWORD, HAMMER, SHURIKEN, SPEAR, BLAZE, BOW, GRENADE, SENTRY]

def dealias(ability: str):
    from src import config
    return config.ability_aliases().get(ability, [ability])
