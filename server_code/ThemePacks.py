"""The paid extra: three theme packs. A story in eight stops, a clue card for each (a short one for children who are being
read to, a riddle for children who read), a map, props to cut out and a small diploma. The drawings are in
theme/assets/ph-print.js; the words below reach the browser only through Party.py, which checks the unlock.

Every home has the eight hiding places (shoes, books, sofa, table, toy box, coats, bed, cake table). The grown-up puts card
2 where card 1 points, and so on. Rules: no weapons, nobody is hurt or locked up, no water, heights, windows, kitchen
appliances or food; the pirates look for a lost flag and the detectives for a mislaid birthday crown, nobody is a thief.
"""
# where the card is hidden: key, what the grown-up reads
PLACES = [("shoes", "By the shoes"), ("books", "On a low shelf, between two books"), ("sofa", "Under a sofa cushion"),
          ("table", "Under the table, taped to a leg"), ("toys", "In the toy box, on top"), ("coats", "In a coat pocket, at child height"),
          ("bed", "Under a pillow"), ("cake", "At the birthday table")]

PACKS = [
    {"key": "pirates", "title": "The Flag of the Merry Gull", "label": "Pirates", "flavour": "blueberry", "icon": "flag",
     "text": "The good ship Merry Gull has lost its flag. The crew follows eight cards across the island and sews it back together.",
     "opening": "Ahoy! I am Captain Dot. The wind blew our flag off the mast in eight pieces. A ship without a flag can't sail to a birthday! Will you help me find it?",
     "ending": "You did it! All eight pieces are here. Lay them side by side, and up goes the flag. Three cheers for the crew of the Merry Gull!",
     "piece": "a piece of the flag", "crew": "Sailor", "prop": "Lay the eight pieces side by side: they make the flag.",
     "diploma": "Sailor of the Merry Gull", "diploma_text": "found the lost flag, followed every card and helped the crew",
     "stops": [
         ("Boot Bay", "Look by the shoes!", "We stand in pairs beside the door and long to walk along the shore. Look where the walkers rest."),
         ("Book Reef", "Look between the books!", "We have spines but never bones, and tales of ships and stepping stones. Look where the stories stand."),
         ("Cushion Cove", "Look under a sofa cushion!", "Four friends can sit on me and dream. I'm softer than I sometimes seem. Look under something square."),
         ("Table Cave", "Look under the table!", "I have four legs but never run. Beneath my roof there's never sun. Duck down and look up."),
         ("Toy Lagoon", "Look in the toy box!", "Bears and blocks and cars asleep, all in one big jumbled heap. Lift the lid."),
         ("Coat Forest", "Look in a coat pocket!", "Our arms hang empty, row by row, until it's time for you to go. Feel in a small cave of cloth."),
         ("Pillow Hill", "Look under a pillow!", "By day I'm flat, at night I hold the sleepiest head, warm or cold. Look under the softest hill."),
         ("Cake Harbour", "Go to the birthday table!", "The ship comes home where candles stand and friends are waiting, hand in hand. The last piece is there.")]},
    {"key": "dinosaurs", "title": "The Egg That Rolled Away", "label": "Dinosaurs", "flavour": "mint", "icon": "dino",
     "text": "A dinosaur egg rolled off in the night and left a trail. Little explorers follow the footprints until the baby is safe at home.",
     "opening": "Hello, explorers! I am Professor Fern. Last night an egg rolled out of its nest. The baby inside is fine, but it would like to be home before its birthday. It left footprints. Shall we follow them?",
     "ending": "Crack, crack... hello, little one! The baby dinosaur is home, just in time for its first birthday. It thinks you are all very kind.",
     "piece": "a piece of the eggshell", "crew": "Explorer", "prop": "Lay the eight pieces side by side: they show who was in the egg.",
     "diploma": "Dinosaur Explorer", "diploma_text": "followed the footprints and brought a baby dinosaur safely home",
     "stops": [
         ("Footprint Flats", "Look by the shoes!", "The biggest footprints in the house are made by us, not by a mouse. Look where your feet get dressed."),
         ("Layered Rocks", "Look between the books!", "Thin layers, pressed so tight and neat, with stories hidden in each sheet. Look between the layers."),
         ("Moss Bank", "Look under a sofa cushion!", "A dinosaur would love to nap upon this wide and squashy lap. Lift the moss."),
         ("Cave of Echoes", "Look under the table!", "A flat stone roof on four straight trees: come in, come in, on hands and knees. Look up."),
         ("Bone Yard", "Look in the toy box!", "Wheels and blocks and ears and tails, all mixed up like fossil snails. Dig gently on top."),
         ("Hanging Vines", "Look in a coat pocket!", "Long green sleeves or blue or red, we hang from hooks and not from bed. Feel in a pouch."),
         ("Feather Nest", "Look under a pillow!", "A nest for you, not for a bird, where goodnight is the final word. Look under the feathers."),
         ("Hatching Place", "Go to the birthday table!", "Warm lights are waiting, small and bright. The egg can hatch where cake is in sight. Run to the party place!")]},
    {"key": "detectives", "title": "The Case of the Missing Crown", "label": "Detectives", "flavour": "chocolate", "icon": "search",
     "text": "The birthday crown was put somewhere safe, so safe that nobody remembers where. Eight clues, one notebook and good eyes.",
     "opening": "Good day, detectives. Inspector Button here. Somebody tidied up the birthday crown so well that nobody can find it. Nobody is in trouble. We need sharp eyes, soft feet and a notebook. Are you ready?",
     "ending": "Case closed! The crown was waiting in the most sensible place of all: next to the cake. Thank you, detectives. You looked, you thought and you helped each other.",
     "piece": "a piece of the picture", "crew": "Detective", "prop": "Lay the eight pieces side by side: they show the crown.",
     "diploma": "Junior Detective", "diploma_text": "looked closely, thought hard and solved the Case of the Missing Crown",
     "stops": [
         ("Clue at the Door", "Look by the shoes!", "Witness one says: I have a tongue but cannot talk. I stay at home unless you walk. Who said that?"),
         ("The Quiet Library", "Look between the books!", "Witness two says: Open me and I will speak without a sound, all day, all week. Who said that?"),
         ("The Soft Suspect", "Look under a sofa cushion!", "Witness three says: People sit on me when they are tired, and lose their coins. Look underneath."),
         ("The Secret Office", "Look under the table!", "Witness four says: You see my top at every meal. Not many know what I conceal. Look below."),
         ("The Crowded Room", "Look in the toy box!", "Witness five says: We are a crowd that never makes a noise until you come to play. Lift the lid."),
         ("The Tall Strangers", "Look in a coat pocket!", "Witness six says: We have shoulders but no heads, and pockets full of nothing. Is it nothing?"),
         ("The Sleepy Witness", "Look under a pillow!", "Witness seven says: I heard a lot of dreams last night. Lift me gently, hold me light."),
         ("Case Closed", "Go to the birthday table!", "The last note says: The crown is where the candles are, it never travelled very far. Go and see!")]},
]
BY_KEY = {p["key"]: p for p in PACKS}
assert all(len(p["stops"]) == len(PLACES) for p in PACKS)


def tasks(pack, band):
    """The eight stops as hunt tasks: what the child hears, and the photo that shows it was found."""
    out = []
    for i, (name, short, riddle) in enumerate(pack["stops"]):
        clue = short if band == "little" else riddle
        out.append({"name": "%s" % name, "clue": clue + " Snap the card when you find it.", "id": "t%s%s%d" % (pack["key"][:2], "l" if band == "little" else "r", i + 1)})
    return out


def teaser(pack):
    """What anybody may see: the story and the first two cards."""
    return {"key": pack["key"], "title": pack["title"], "label": pack["label"], "text": pack["text"], "flavour": pack["flavour"],
            "opening": pack["opening"], "sample": [{"name": n, "short": s, "riddle": r} for n, s, r in pack["stops"][:2]]}


def sheets(pack):
    """The whole pack for the printer (only for people who may use it)."""
    return {"key": pack["key"], "title": pack["title"], "label": pack["label"], "opening": pack["opening"], "ending": pack["ending"],
            "piece": pack["piece"], "crew": pack["crew"], "prop": pack["prop"], "diploma": pack["diploma"], "diploma_text": pack["diploma_text"],
            "stops": [{"name": n, "short": s, "riddle": r, "place": PLACES[i][0], "where": PLACES[i][1]} for i, (n, s, r) in enumerate(pack["stops"])]}
