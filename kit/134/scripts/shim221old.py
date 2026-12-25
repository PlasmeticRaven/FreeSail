"""The tip 590287e1's behaviour on the mended tree: nobody tells the sleeping captain."""
from freesail.world.brains import FarCaptain
FarCaptain._captain_asleep = lambda self: None
