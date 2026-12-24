"""Preview of an exported model: python sheet.py <Name> [out.png] - 3/4 view and straight down, untouched / half broken / about to break."""
from common import *
name = sys.argv[1]; path = sys.argv[2] if len(sys.argv) > 2 else f"{WORK}/{name}.png"
glow = {"Treasure": lambda d: 0.3 + 1.3 * d, "Meteor": lambda d: 0.55 + 2.0 * d}.get(name, lambda d: 1.0)
sheet(name, path, glow=glow, res=int(os.environ.get("RES", "420")), samples=int(os.environ.get("SPP", "24")))
