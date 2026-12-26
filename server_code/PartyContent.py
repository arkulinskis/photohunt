"""Everything a planned party is made of besides the library of 100: outdoor tasks (each with an equal indoor twin for the
rain plan), learning tasks for schools and camps, surprise tasks, team animals and the jobs in a team. Data only.

Every task is (text, timer, proof). Rules for new ones: nothing with fire, water, windows, roads, heights, picking or eating
plants, or food; photos of things, never of people. Never reuse an id. Voices: tools/make_task_voices.py records them all.
"""

# id: (ages l = 3-5, m = 6-8, b = 9-12; outdoors; the equal indoor task that takes its place when it rains)
_OUT = {
    "o01": ("lmb", ("Find a leaf on the ground that is longer than your finger and snap it.", 0, "photo"), ("Find something flat and green and snap it.", 0, "photo")),
    "o02": ("lm", ("Find a stick on the grass and lay it next to your shoe. Snap both.", 0, "photo"), ("Lay a pencil next to your shoe. Snap both.", 0, "photo")),
    "o03": ("lm", ("Find something round outside, like a stone or a ball, and snap it.", 0, "photo"), ("Find something round in this room and snap it.", 0, "photo")),
    "o04": ("lmb", ("Snap something yellow outside.", 0, "photo"), ("Snap something yellow indoors.", 0, "photo")),
    "o05": ("l", ("Hop like a rabbit from one tree to the next.", 0, "done"), ("Hop like a rabbit from one chair to the next.", 0, "done")),
    "o06": ("lm", ("Stand as still as a tree until the timer ends.", 15, "done"), ("Stand as still as a lamp until the timer ends.", 15, "done")),
    "o07": ("lmb", ("Snap a tree trunk with rough bark. Feel it first.", 0, "photo"), ("Snap something that feels rough, like a basket or a brush.", 0, "photo")),
    "o08": ("lm", ("Find a shadow with a funny shape and snap it.", 0, "photo"), ("Make a funny shape with a sock and snap it.", 0, "photo")),
    "o09": ("mb", ("Lay a smiley face on the grass with sticks and leaves from the ground.", 0, "photo"), ("Lay a smiley face on the floor with toys and socks.", 0, "photo")),
    "o10": ("mb", ("Find three leaves with different shapes on the ground. Snap them in a row.", 0, "photo"), ("Find three spoons, pens or toys with different shapes. Snap them in a row.", 0, "photo")),
    "o11": ("mb", ("Throw a ball or a rolled-up jacket to a friend and back 10 times.", 0, "done"), ("Roll a sock ball to a friend and back 10 times.", 0, "done")),
    "o12": ("lm", ("Listen with your eyes closed until the timer ends. Then say what you heard.", 15, "done"), ("Close your eyes until the timer ends. Then say what you heard in the house.", 15, "done")),
    "o13": ("mb", ("Snap a pattern outside: a fence, a net or a row of stones.", 0, "photo"), ("Snap a pattern indoors: a rug, a blanket or a row of books.", 0, "photo")),
    "o14": ("b", ("Find something in nature that looks the same on both sides. Snap it.", 0, "photo"), ("Find something at home that looks the same on both sides. Snap it.", 0, "photo")),
    "o15": ("b", ("Measure a tree trunk with your arms: how many hugs around is it?", 0, "done"), ("Measure the sofa with your hands: how many hands long is it?", 0, "done")),
    "o16": ("mb", ("Build a tiny house for a ladybird from things on the ground and snap it.", 0, "photo"), ("Build a tiny house for a toy from books and cushions and snap it.", 0, "photo")),
    "o17": ("lmb", ("Snap something that was once part of a tree.", 0, "photo"), ("Snap something made of wood.", 0, "photo")),
    "o18": ("b", ("Take a picture where something small looks huge. Get down low!", 0, "photo"), ("Take a picture where a small toy looks huge. Get down low!", 0, "photo")),
    "o19": ("lm", ("Walk like a bear to the nearest bench and back.", 0, "done"), ("Walk like a bear to the door and back.", 0, "done")),
    "o20": ("b", ("Write your team's first letter on the grass with sticks and snap it.", 0, "photo"), ("Write your team's first letter on the floor with toys and snap it.", 0, "photo")),
    "o21": ("m", ("Find something soft outside, like moss or a feather. Look, don't touch, and snap it.", 0, "photo"), ("Find something soft indoors, like a cushion, and snap it.", 0, "photo")),
    "o22": ("mb", ("Count the trees you can see from here. Say the number out loud.", 0, "done"), ("Count the chairs in the house. Say the number out loud.", 0, "done")),
}
TWINS = {k: "i" + k[1:] for k in _OUT}

# learning tasks for schools and camps: subject -> age band -> tasks. Things, not people.
SUBJECTS = [("shapes", "Shapes and patterns"), ("numbers", "Counting and measuring"), ("letters", "Letters and words"), ("nature", "Nature and materials")]
_LEARN = {
    "shapes": {
        "l": ["Find a circle and snap it.", "Find something square and snap it.", "Find something with stripes and snap it.", "Find something with dots and snap it.", "Make a triangle with three pencils and snap it.", "Find something shaped like a box and snap it."],
        "m": ["Find something with four right angles and snap it.", "Find a pattern that repeats and snap it.", "Make a shape with five sides from pencils and snap it.", "Find a cylinder and snap it.", "Find something you can fold in two equal halves and snap it.", "Find two different triangles and snap them."],
        "b": ["Find something with a line of symmetry. Snap it and show where the line goes.", "Find an angle bigger than a right angle and snap it.", "Find parallel lines and snap them.", "Build a pattern of three things that repeats twice and snap it.", "Find a shape inside another shape and snap it.", "Find a prism that isn't a box and snap it."]},
    "numbers": {
        "l": ["Find five things that are the same and snap them.", "Put three things in a row from small to big and snap them.", "Find the number 7 and snap it.", "Find something longer than your arm and snap it.", "Make two equal groups of things and snap them.", "Find something lighter than a book and snap it."],
        "m": ["Find something about 10 centimetres long and snap it next to a ruler.", "Make a group of 12 things in rows of 3 and snap it.", "Find a number bigger than 100 and snap it.", "Measure a table in pencils and snap the last pencil.", "Find something that comes in pairs and snap it.", "Show one half of something and snap it."],
        "b": ["Find something about 1 metre long and snap it with a ruler beside it.", "Show three quarters with things from the room and snap it.", "Find a decimal number and snap it.", "Arrange 24 things so that you can count them fast and snap it.", "Estimate how many books are on one shelf, count them, and snap the shelf.", "Find something with a perimeter of about 80 centimetres and snap it."]},
    "letters": {
        "l": ["Find the first letter of the word cat and snap it.", "Find something that begins with S and snap it.", "Make the letter T with two pencils and snap it.", "Find a word with three letters and snap it.", "Find something that rhymes with hat and snap it.", "Find a big letter and a small letter and snap them."],
        "m": ["Find a word with a double letter and snap it.", "Find something that begins and ends with the same letter and snap it.", "Find a question mark and snap it.", "Find a word with three syllables and snap it.", "Lay a word with things from the room and snap it.", "Find two things whose names rhyme and snap them."],
        "b": ["Find a word in another language and snap it.", "Find a sentence with a comma and snap it.", "Find an adjective on a poster or a book cover and snap it.", "Find a compound word, like bookshelf, and snap the word or the thing.", "Find three things in alphabetical order and snap them in a row.", "Find a word that has another word hidden in it and snap it."]},
    "nature": {
        "l": ["Find something made of wood and snap it.", "Find something soft and snap it.", "Find something you can see through and snap it.", "Find a leaf, or a picture of one, and snap it.", "Find something smooth and something rough. Snap them together.", "Find a picture of an animal and snap it."],
        "m": ["Find something made of metal and snap it.", "Find something that was once alive and snap it.", "Find a plant, or a picture of one, and snap a leaf.", "Find something that bends and springs back. Snap it.", "Find something made to be used again and again, and snap it.", "Find something that keeps the warmth in and snap it."],
        "b": ["Find something made of two materials and snap where they meet.", "Find something that could be recycled and snap it.", "Find a tool that works as a lever and snap it.", "Find something in nature with veins or rings and snap it.", "Find something that insulates and snap it.", "Find proof that an animal or an insect was here, or a picture of one, and snap it."]},
}

SURPRISES = [("u01", "Surprise! Everybody freeze like a statue until the timer ends.", 10, "done"),
             ("u02", "Surprise! Find something pink, like strawberry frosting, and snap it.", 0, "photo"),
             ("u03", "Surprise! Do a victory dance for the cake.", 10, "done"),
             ("u04", "Surprise! Bring one soft toy to the cake table and snap it there.", 0, "photo"),
             ("u05", "Surprise! Draw a balloon and snap it.", 60, "photo"),
             ("u06", "Surprise! Say something nice to somebody in another team.", 0, "done")]
QUIET_SURPRISES = [("u11", "Something extra: draw a small star for the birthday table and snap it.", 0, "photo"),
                   ("u12", "Something extra: find your favourite colour and snap it.", 0, "photo"),
                   ("u13", "Something extra: choose one soft thing and snap it.", 0, "photo")]


def _task(tid, cat, row, **more):
    d = {"id": tid, "cat": cat, "text": row[0], "timer": row[1], "proof": row[2]}
    d.update(more)
    return d


OUT = [_task(k, "outside", v[1], ages=v[0], twin=TWINS[k]) for k, v in _OUT.items()]
TWIN_TASKS = [_task(TWINS[k], "inside", v[2]) for k, v in _OUT.items()]
LEARN = {s: {band: [_task("e%s%s%d" % ("abcd"[[k for k, _ in SUBJECTS].index(s)], band, i + 1), "learn", (t, 0, "photo")) for i, t in enumerate(ts)]
             for band, ts in bands.items()} for s, bands in _LEARN.items()}
EXTRAS = [_task(i, "surprise", (t, s, p)) for i, t, s, p in SURPRISES + QUIET_SURPRISES]
BY_ID = {t["id"]: t for t in OUT + TWIN_TASKS + EXTRAS + [t for b in LEARN.values() for ts in b.values() for t in ts]}

# teams: animals instead of names (ph-party.js draws each one; the topper "a-fox" is the fox)
ANIMALS = [("fox", "Team Fox"), ("frog", "Team Frog"), ("owl", "Team Owl"), ("rabbit", "Team Rabbit"), ("bear", "Team Bear"),
           ("penguin", "Team Penguin"), ("cat", "Team Cat"), ("lion", "Team Lion"), ("koala", "Team Koala"), ("panda", "Team Panda"),
           ("tiger", "Team Tiger"), ("mouse", "Team Mouse")]
ANIMAL_NAME = dict(ANIMALS)
ANIMAL_COLOUR = dict(zip([k for k, _ in ANIMALS], ["orange", "mint", "berry", "pink", "lemon", "blue"] * 2))
# each child in a relay team is a picture, not a name (the cake toppers), so nobody has to type anything
BADGES = [("star", "Star"), ("heart", "Heart"), ("moon", "Moon"), ("flower", "Flower"), ("fish", "Fish"), ("rocket", "Rocket")]
