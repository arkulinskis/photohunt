"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the one-time price unlocks (shown on the offer); keep each line short
    PRICE      the one-time price in US dollars
Checked on the server: Party.create_theme_hunt (theme packs) and Party.book_designs (photo book looks). Nothing that was free
before is locked, and photo deletion, privacy, the calm version and joining never are.
"""
APP_NAME = "PhotoHunt"
FREE = [
    "Every kind of hunt, for as many parties as you like",
    "Party in ten minutes, with everything to print",
    "Team relay, rain plan, pace control and the calm version",
    "School and camp hunts, invitations, the photo book in one look",
]
PAID = [
    "Three theme packs: pirates, dinosaurs, detectives",
    "Each with 8 printable clue cards, a map, props and a diploma",
    "Four more looks for the photo book",
]
PRICE = 9
CAPS = {}
FREE_CAPS = {}
