"""Planning and steering a party: "Party in ten minutes", team relay, the rain plan, pace control, theme packs, school and
camp hunts, invitations and what the printer needs. The rules of a hunt stay in Game.py, photos in Photos.py.

    plan = {"age": "little"|"middle"|"big"|"mixed", "children": 1-30, "readers": how many of them can read (mixed only),
            "place": "home"|"park"|"rain", "calm": bool, "start": "HH:MM" or "", "seed": int}
The same plan always gives the same hunt (seed), so what a visitor saw before signing up is what they get.
"""
import datetime as dt
import random
import re
import secrets

import anvil.server
import anvil.users
from anvil.tables import app_tables
import anvil.tables as tables

from . import common as C
from . import Game, Hunts, Lifetime, PartyContent, Photos, TaskLibrary, ThemePacks

COUNT = {"little": 6, "middle": 8, "big": 10, "mixed": 8}
MINUTES = {"little": 15, "middle": 20, "big": 20, "mixed": 20}
AGE_LABEL = {"little": "ages 3 to 5", "middle": "ages 6 to 8", "big": "ages 9 to 12", "mixed": "mixed ages"}
PLACE_LABEL = {"home": "at home", "park": "outside", "rain": "indoors on a rainy day"}
# noisy ones stay out of a calm hunt
LOUD = {"m01", "m08", "m16", "m20", "s04", "s07", "s08", "s11", "s14", "h06", "b02", "b04", "p08", "p09", "m12", "m15"}


def _int(v, low, high, default):
    try:
        return max(low, min(high, int(v)))
    except (TypeError, ValueError):
        return default


def _clean_plan(d):
    d = d if isinstance(d, dict) else {}
    age = d.get("age") if d.get("age") in COUNT else "middle"
    children = _int(d.get("children"), 1, 30, 8)
    start = str(d.get("start") or "")
    return {"age": age, "children": children, "readers": _int(d.get("readers"), 0, children, children // 2) if age == "mixed" else 0,
            "place": d.get("place") if d.get("place") in Game.PLACES else "home", "calm": bool(d.get("calm")),
            "start": start if re.match(r"^([01]\d|2[0-3]):[0-5]\d$", start) else "", "seed": _int(d.get("seed"), 0, 10 ** 6, 1)}


def _bands(p):
    if p["age"] == "mixed":
        return ["big"] * p["readers"] + ["little"] * (p["children"] - p["readers"])
    return [p["age"]] * p["children"]


def _teams(p):
    n = p["children"]
    if n < 4:
        return []
    size = 2 if (p["calm"] and n <= 8) else 3
    made = Game.balance(_bands(p), max(2, min(n // 2, (n + size - 1) // size)))
    keys = [k for k, _ in PartyContent.ANIMALS]
    r = random.Random(p["seed"])
    r.shuffle(keys)
    return [{"key": keys[i], "members": m} for i, m in enumerate(made)]


def _pick(p):
    """The tasks of a plan, easiest pair first."""
    r = random.Random(p["seed"] * 7 + 3)
    band = {"little": "l", "middle": "m", "big": "b", "mixed": "m"}[p["age"]]
    n = COUNT[p["age"]]
    age = p["age"] if p["age"] != "mixed" else "middle"
    if p["place"] == "park":
        pool = [t for t in PartyContent.OUT if band in t["ages"]]
        r.shuffle(pool)
        return pool[:n]
    packs = {"home": ["colours", "brainy", "rainy"], "rain": ["rainy", "wiggle", "colours"]}[p["place"]]
    if p["calm"]:
        packs = ["calm", "colours", "brainy"]
    out: list = []
    pools = []
    for key in packs:
        ids = [i for i in TaskLibrary.PACKS_BY_KEY[key]["ids"][age] if not (p["calm"] and i in LOUD)]
        r.shuffle(ids)
        pools.append(ids)
    while len(out) < n and any(pools):
        for ids in pools:   # one from each in turn: seek, move, think
            while ids and ids[0] in out:
                ids.pop(0)
            if ids and len(out) < n:
                out.append(ids.pop(0))
    return [TaskLibrary.BY_ID[i] for i in out]


def _clock(start, minutes):
    if not start:
        return "%d:%02d" % (minutes // 60, minutes % 60)
    t = int(start[:2]) * 60 + int(start[3:]) + minutes
    return "%02d:%02d" % (t // 60 % 24, t % 60)


def run_sheet(start, minutes, calm, teams):
    """The party on one page: [{"at", "what", "tip"}]. Without a start time the clock counts from the first guest."""
    rows = [(0, "Children arrive", "Free play, or drawing at a table for those who would rather not chat yet." if calm else "Free play while everybody arrives."),
            (20, "Teams and the QR code", "Give each team its card and one phone or tablet." if teams else "Each child, or two together, gets a phone or tablet."),
            (30, "The hunt", "Open the live board. You can pause, add time or send a surprise task."),
            (30 + minutes, "Candles on the tablets", "Everybody blows out their cake on the screen. Awards for all."),
            (40 + minutes, "Cake and presents", "The live board can bring the hunt to an end exactly when the cake is ready."),
            (75 + minutes, "Quiet time" if calm else "One more game", "Cushions, books, drawing. Nobody has to join in." if calm else "Freeze dance, or a second small hunt."),
            (100 + minutes, "Goodbye", "Certificates and thank-you pages can come later, from the album.")]
    return [{"at": _clock(start, m), "what": w, "tip": t} for m, w, t in rows]


def _plan(p):
    tasks = _pick(p)
    teams = _teams(p)
    row = {"teams": teams}
    prep = ["Charge %s" % ("one phone or tablet per team (%d)" % len(teams) if teams else "a phone or tablet for each child or pair"),
            "Print the QR card, or open the live board on a big screen", "Close the rooms that are not part of the hunt"]
    if p["place"] == "park":
        prep[2] = "Walk the ground first and show the children where the hunt ends, well away from roads and water"
        prep.append("If it rains, press Rain plan on the live board: every task turns into an indoor one")
    if any(word in t["text"] for t in tasks for word in ("Draw", "paper")):
        prep.append("Put paper and pencils on a table")
    if p["calm"]:
        prep.append("Make a quiet place: a corner with cushions where nobody has to do anything")
    minutes = MINUTES[p["age"]]
    return dict(p, tasks=[{"id": t["id"], "text": t["text"], "timer": t["timer"], "proof": t["proof"]} for t in tasks],
                teams=Game.teams_public(row), minutes=minutes, prep=prep, sheet=run_sheet(p["start"], minutes, p["calm"], bool(teams)),
                title="A hunt %s, %s" % (PLACE_LABEL[p["place"]], AGE_LABEL[p["age"]]))


@anvil.server.callable
def party_plan(plan):
    """A whole party from four answers: tasks, teams, run-sheet and what to put ready. Anybody may plan and print."""
    if C.rate_limited("plan", 120, 600):
        return C.fail("That's a lot of plans. Take a breath and try again in a few minutes.")
    return C.ok(plan=_plan(_clean_plan(plan)))


def _room(me):
    """An error message when this account can't have another hunt right now, else None."""
    if C.rate_limited("create_hunt", 30, 3600):
        return "That's a lot of new hunts in one hour. Try again a little later."
    if len([h for h in app_tables.hunts.search(owner=me) if not h["is_demo"]]) >= 60:
        return "You have 60 hunts. Delete an old one to make room."
    return None


def _add_tasks(h, tasks, outdoor=False):
    n = len(Game.treasures(h))
    for i, t in enumerate(tasks):
        app_tables.treasures.add_row(hunt=h, position=n + i + 1, kind="task", name=C.short(t["text"], (t.get("name") or "")[:60]), clue=t["text"],
                                     task_id=t["id"], timer=t["timer"], proof=t["proof"], outdoor=outdoor or None, created=C.now(), is_demo=False)


def _new(me, settings, utc_offset, **more):
    s, err = Hunts.clean_settings(settings)
    if err or not s:
        return None, err or "That didn't work."
    h = app_tables.hunts.add_row(owner=me, code=Game.new_code(), status="draft", created=C.now(), updated=C.now(), is_demo=False,
                                 utc_offset=_int(utc_offset, -840, 840, 0), **dict(s, **more))
    return h, None


@anvil.server.callable(require_user=True)
def create_party(plan, name="", utc_offset=0):
    """The planned hunt, ready to print and to scan."""
    me = C.require_user()
    err = _room(me)
    if err:
        return C.fail(err)
    p = _clean_plan(plan)
    who = C.text(name, 30)
    pl = _plan(p)
    little = p["age"] == "little"
    h, err = _new(me, {"title": ("%s's party hunt" % who) if who else pl["title"], "birthday_name": who, "kind": "task",
                       "flavour": {"home": "strawberry", "park": "mint", "rain": "blueberry"}[p["place"]],
                       "time_limit": 0 if (little or p["calm"]) else 20, "win_style": "together" if little and not pl["teams"] else "race",
                       "start_mode": "together", "match_mode": "honour", "strictness": "easy" if little else "normal", "calm": p["calm"],
                       "place": p["place"], "message": "Listen to each task and do it together. Every task lights a candle!"},
                  utc_offset, teams=_teams(p) or None)
    if h is None:
        return C.fail(err or "That didn't work.")
    _add_tasks(h, _pick(p), outdoor=p["place"] == "park")
    return C.ok(hunt=Game.hunt_dict(h))


# ---------------------------------------------------------------- team relay
@anvil.server.callable(require_user=True)
def set_teams(hunt_id, bands, teams=0):
    """Turn a hunt into a team relay: bands = one of "little"/"middle"/"big" per child (no names). [] = everybody for themselves."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    if Game.players(h):
        return C.fail("Somebody has already joined. Press Play again on the live board first, then change the teams.")
    bands = [b for b in (bands if isinstance(bands, list) else []) if b in ("little", "middle", "big")][:36]
    if not bands:
        h.update(teams=None, updated=C.now())
        return C.ok(hunt=Game.hunt_dict(h))
    if len(bands) < 2:
        return C.fail("A relay needs at least two children.")
    n = _int(teams, 0, 12, 0) or max(1, round(len(bands) / 3.0))
    n = min(n, max(1, len(bands) // 2))   # nobody plays a relay alone
    made = Game.balance(bands, n)
    keys = [k for k, _ in PartyContent.ANIMALS]
    random.Random(h["code"]).shuffle(keys)
    h.update(teams=[{"key": keys[i], "members": m} for i, m in enumerate(made)], updated=C.now())
    return C.ok(hunt=Game.hunt_dict(h))


@anvil.server.callable(require_user=True)
def set_calm(hunt_id, on=True):
    """The calm version on or off, also while the hunt runs: no clock, no ranking, softer sounds."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    if h["school"]:
        return C.fail("A class hunt never has a clock or a ranking.")
    if on and h["status"] == "live":
        h["ends_at"] = None
    elif h["calm"] and not on and h["status"] == "live" and h["time_limit"]:
        # the clock comes back with what was left of it, and never with less than ten minutes
        base, limit = Game.clock_now(h), dt.timedelta(minutes=int(h["time_limit"]))
        latest = base - limit + min(limit, dt.timedelta(minutes=10))
        if (h["start_mode"] or "together") == "together":
            h["ends_at"] = max(h["started"] or base, latest) + limit
        else:
            for p in Game.players(h):
                if p["started"] is not None and p["finished"] is None:
                    p["started"] = max(p["started"], latest)
    h.update(calm=bool(on), updated=C.now())
    return C.ok(hunt=Game.hunt_dict(h, counts=False))


# ---------------------------------------------------------------- rain plan
@anvil.server.callable(require_user=True)
@tables.in_transaction
def rain_plan(hunt_id, on=True):
    """Swap every outdoor task for its equal indoor one (or back). The rows stay the same, so finds and candles stay too."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    ts = Game.treasures(h)
    n = 0
    if on:
        used = {t["task_id"] for t in ts}
        spare = [t for t in TaskLibrary.TASKS if t["cat"] == "find" and t["id"] not in used]
        for t in ts:
            if not t["outdoor"] or t["swap"]:
                continue
            twin = PartyContent.BY_ID.get(PartyContent.TWINS.get(t["task_id"] or "", ""))
            if twin is None:   # the grown-up's own outdoor treasure: an easy thing to find indoors takes its place
                twin = spare.pop(0) if spare else TaskLibrary.BY_ID["f01"]
            old = {k: t[k] for k in ("kind", "name", "clue", "task_id", "timer", "proof")}
            t.update(swap=dict(old, at=C.iso(C.now())), kind="task", name=C.short(twin["text"]), clue=twin["text"], task_id=twin["id"],
                     timer=twin["timer"], proof=twin["proof"])
            n += 1
    else:
        for t in ts:
            if t["swap"]:
                old = t["swap"]
                t.update(swap=None, **{k: old.get(k) for k in ("kind", "name", "clue", "task_id", "timer", "proof")})
                n += 1
    h.update(rain=bool(on), updated=C.now())
    return C.ok(swapped=n, hunt=Game.hunt_dict(h))


# ---------------------------------------------------------------- pace control
def _shift(h, delta, low=None):
    """Move every running clock by delta. low = nobody's end comes closer than this many seconds from now."""
    base = Game.clock_now(h)
    floor = base + dt.timedelta(seconds=low) if low else None
    if h["ends_at"] is not None:
        end = h["ends_at"] + delta
        h["ends_at"] = max(end, min(floor, h["ends_at"])) if floor is not None else end
    if (h["start_mode"] or "together") == "self" and h["time_limit"] and not h["calm"]:
        for p in Game.players(h):
            if p["started"] is not None and p["finished"] is None:
                limit = dt.timedelta(minutes=int(h["time_limit"]))
                start = p["started"] + delta
                p["started"] = max(start, min(floor - limit, p["started"])) if floor is not None else start


@anvil.server.callable(require_user=True)
@tables.in_transaction
def set_pace(hunt_id, action, value=0):
    """action: pause | resume | slower | faster (value minutes) | cake (the hunt ends in value minutes) | free (no end time)."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    Game.tick(h)
    if h["status"] != "live":
        return C.fail("The hunt isn't running.")
    m = _int(value, 1, 90, 5)
    now = C.now()
    if action == "pause":
        if h["paused_at"] is None:
            h["paused_at"] = now
    elif action == "resume":
        if h["paused_at"] is not None:
            gap = now - h["paused_at"]
            if h["ends_at"] is not None:
                h["ends_at"] = h["ends_at"] + gap
            for p in Game.players(h):
                if p["started"] is not None and p["finished"] is None:
                    p["started"] = min(p["started"] + gap, now)
            h["paused_at"] = None
    elif action == "slower":
        _shift(h, dt.timedelta(minutes=m))
    elif action == "faster":
        _shift(h, -dt.timedelta(minutes=m), low=60)
    elif action == "cake":
        h["ends_at"] = Game.clock_now(h) + dt.timedelta(minutes=m)
    elif action == "free":
        h["ends_at"] = None
    else:
        return C.fail("That button does nothing here.")
    return C.ok(hunt=Game.hunt_dict(h, counts=False))


@anvil.server.callable(require_user=True)
def surprise_ideas(hunt_id):
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    used = {t["task_id"] for t in Game.treasures(h)}
    rows = PartyContent.QUIET_SURPRISES if Game.quiet(h) else PartyContent.SURPRISES
    return C.ok(ideas=[{"id": i, "text": t} for i, t, _s, _p in rows if i not in used])


@anvil.server.callable(require_user=True)
@tables.in_transaction
def send_surprise(hunt_id, task_id="", own=""):
    """One more candle for everybody, right now. Children who already filled their cake get to play again."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    Game.tick(h)
    if h["status"] != "live":
        return C.fail("Start the hunt first. A surprise goes to children who are playing.")
    if (h["kind"] or "") == "bingo":
        return C.fail("A bingo card has no room for a surprise.")
    ts = Game.treasures(h)
    if len(ts) >= Game.MAX_TREASURES or len([t for t in ts if t["bonus"]]) >= 5:
        return C.fail("That's enough surprises for one hunt.")
    task = PartyContent.BY_ID.get(task_id if isinstance(task_id, str) else "")
    text = C.text(own, 200)
    if task is not None and task["cat"] == "surprise":
        text, tid, timer, proof = task["text"], task["id"], task["timer"], task["proof"]
    elif len(text) >= 3:
        tid, timer, proof = None, 0, "done"
    else:
        return C.fail("Pick a surprise, or write one.")
    app_tables.treasures.add_row(hunt=h, position=len(ts) + 1, kind="task", name=C.short(text), clue=text, task_id=tid, timer=timer,
                                 proof=proof, bonus=True, created=C.now(), is_demo=False)
    for p in Game.players(h):
        if p["finished"] is not None:
            p.update(finished=None, stickers=[])
    return C.ok()


# ---------------------------------------------------------------- theme packs (the paid extra)
def _theme(key):
    return ThemePacks.BY_KEY.get(key if isinstance(key, str) else "")


@anvil.server.callable
def theme_packs():
    """What anybody may see: each story and its first two cards."""
    return C.ok(packs=[ThemePacks.teaser(p) for p in ThemePacks.PACKS], unlocked=Lifetime.unlocked(anvil.users.get_user()))


@anvil.server.callable(require_user=True)
def create_theme_hunt(theme, age="middle", name="", utc_offset=0):
    me = C.require_user()
    pack = _theme(theme)
    if pack is None:
        return C.fail("Pick a theme pack.")
    if not Lifetime.unlocked(me):
        return C.fail("Theme packs are part of the one-time unlock.")
    err = _room(me)
    if err:
        return C.fail(err)
    band = age if age in ("little", "middle", "big") else "middle"
    who = C.text(name, 30)
    h, err = _new(me, {"title": pack["title"], "birthday_name": who, "kind": "task", "flavour": pack["flavour"],
                       "time_limit": 0 if band == "little" else 30, "win_style": "together", "start_mode": "together", "match_mode": "honour",
                       "strictness": "easy", "message": pack["opening"][:160]}, utc_offset, theme=pack["key"])
    if h is None:
        return C.fail(err or "That didn't work.")
    _add_tasks(h, [{"id": t["id"], "name": t["name"], "text": t["clue"], "timer": 0, "proof": "photo"} for t in ThemePacks.tasks(pack, band)])
    return C.ok(hunt=Game.hunt_dict(h))


BOOK_FREE = [{"key": "milk", "name": "Strawberry milk", "paper": "#FFFFFF", "ink": "#3A1E2A", "accent": "#C2255C", "soft": "#FFE6EC", "motif": "dots"}]
BOOK_PAID = [{"key": "pirates", "name": "Island map", "paper": "#FFFBF0", "ink": "#22314A", "accent": "#2B5C8A", "soft": "#F1E3BF", "motif": "waves"},
             {"key": "dinosaurs", "name": "Fern and footprint", "paper": "#FBFEF6", "ink": "#26402E", "accent": "#2F7A4A", "soft": "#DDF0D2", "motif": "ferns"},
             {"key": "detectives", "name": "Case file", "paper": "#FFFDF8", "ink": "#2E2620", "accent": "#8A4B22", "soft": "#EFE2CF", "motif": "file"},
             {"key": "night", "name": "Balloons at dusk", "paper": "#FFFFFF", "ink": "#2B2350", "accent": "#5B45B0", "soft": "#E7E2FB", "motif": "balloons"}]


@anvil.server.callable(require_user=True)
def book_designs():
    """The looks of the photo book. The free one is complete; the others arrive with the unlock."""
    has = Lifetime.unlocked(C.require_user())
    return C.ok(designs=[dict(d, locked=False) for d in BOOK_FREE] +
                        [dict(d, locked=False) if has else {"key": d["key"], "name": d["name"], "locked": True} for d in BOOK_PAID])


# ---------------------------------------------------------------- school and camp
@anvil.server.callable
def school_options():
    """What the school page offers, with every task written out so a teacher can read it first."""
    return C.ok(subjects=[{"key": k, "label": label, "tasks": {name: [t["text"] for t in PartyContent.LEARN[k][letter]] for name, letter in (("little", "l"), ("middle", "m"), ("big", "b"))}}
                         for k, label in PartyContent.SUBJECTS], animals=[n for _k, n in PartyContent.ANIMALS])


@anvil.server.callable(require_user=True)
def create_school_hunt(subject, age="middle", groups=4, check=True, utc_offset=0):
    """Supervised groups, animal names, learning tasks, photos gone at the end of the day. No child types anything."""
    me = C.require_user()
    if subject not in PartyContent.LEARN:
        return C.fail("Pick a subject.")
    err = _room(me)
    if err:
        return C.fail(err)
    letter = {"little": "l", "middle": "m", "big": "b"}.get(age if isinstance(age, str) else "", "m")
    n = _int(groups, 1, 12, 4)
    label = dict(PartyContent.SUBJECTS)[subject]
    h, err = _new(me, {"title": label, "kind": "task", "flavour": "lemon", "time_limit": 0, "win_style": "race", "start_mode": "together",
                       "match_mode": "judge" if check else "honour", "strictness": "easy",
                       "message": "Stay with your group and your grown-up. Take pictures of things, not of people."},
                  utc_offset, school=True, teams=[{"key": k, "members": []} for k, _ in PartyContent.ANIMALS[:n]])
    if h is None:
        return C.fail(err or "That didn't work.")
    _add_tasks(h, PartyContent.LEARN[subject][letter])
    return C.ok(hunt=Game.hunt_dict(h))


# ---------------------------------------------------------------- photos: keep or let go
@anvil.server.callable(require_user=True)
def keep_photos(hunt_id, days):
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    if not Photos.keep(h, _int(days, 0, 400, 0)):
        return C.fail("Pick one of the dates.")
    return C.ok(info=Photos.info(h, Game.finds(h)))


# ---------------------------------------------------------------- invitations
def _invite_dict(h, owner=False):
    d = dict(h["invite"] or {})
    d["until"] = C.iso(h["invite_until"])
    d["flavour"] = h["flavour"] or "strawberry"
    if owner:
        d["key"] = h["invite_key"]
    return d


@anvil.server.callable(require_user=True)
def get_my_invite(hunt_id):
    """The invitation as saved, or a first draft with a teaser from the hunt."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    Photos.sweep()
    if h["invite_key"] and h["invite"]:
        return C.ok(invite=_invite_dict(h, owner=True), saved=True)
    first = next((t for t in Game.treasures(h) if t["clue"]), None)
    pack = _theme(h["theme"] or "")
    teaser = pack["opening"] if pack else (first["clue"] if first is not None else "")
    who = h["birthday_name"] or ""
    return C.ok(saved=False, invite={"headline": ("%s is having a birthday!" % who) if who else "You are invited to a party!", "date": "", "time": "",
                                     "place": "", "note": "", "teaser": teaser[:240], "flavour": h["flavour"] or "strawberry"})


@anvil.server.callable(require_user=True)
def save_invite(hunt_id, fields, new_link=False):
    """fields: headline, date "YYYY-MM-DD", time, place, note, teaser. The page closes at the end of the party day."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    f = fields if isinstance(fields, dict) else {}
    d = {"headline": C.text(f.get("headline"), 80), "date": C.text(f.get("date"), 10), "time": C.text(f.get("time"), 40),
         "place": C.text(f.get("place"), 120), "note": C.text(f.get("note"), 240, multiline=True), "teaser": C.text(f.get("teaser"), 240, multiline=True)}
    if len(d["headline"]) < 2:
        return C.fail("Give the invitation a headline.")
    if len(d["teaser"]) < 3:
        return C.fail("Write the first clue: it is the fun part.")
    try:
        day = dt.datetime.strptime(d["date"], "%Y-%m-%d").replace(hour=12, tzinfo=dt.timezone.utc)
    except ValueError:
        return C.fail("Pick the day of the party.")
    until = Photos.end_of_day(day - dt.timedelta(minutes=Photos.offset(h)), Photos.offset(h))
    if until <= C.now():
        return C.fail("That day is over. Pick the day of the party.")
    if until > C.now() + dt.timedelta(days=366):
        return C.fail("Pick a day within the next year.")
    key = h["invite_key"] if (h["invite_key"] and not new_link) else secrets.token_urlsafe(18)
    h.update(invite=d, invite_key=key, invite_until=until)
    return C.ok(invite=_invite_dict(h, owner=True))


@anvil.server.callable(require_user=True)
def close_invite(hunt_id):
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me)
    if h is None:
        return C.fail("You can only change your own hunts.")
    h.update(invite=None, invite_key=None, invite_until=None)
    return C.ok()


@anvil.server.callable
def open_invite(key):
    """The page behind an invitation link: what the parent typed and the first clue. Never the hunt's code or who comes."""
    if C.rate_limited("invite", 60, 600):
        return C.fail("Too many tries. Wait a few minutes and try again.")
    h = app_tables.hunts.get(invite_key=key) if isinstance(key, str) and 20 <= len(key) <= 40 else None
    if h is None or not h["invite"] or h["invite_until"] is None or h["invite_until"] <= C.now():
        return C.fail("This invitation has closed. Invitations close at the end of the party day.")
    return C.ok(invite=_invite_dict(h))


# ---------------------------------------------------------------- for the printer
@anvil.server.callable(require_user=True)
def print_pack(hunt_id):
    """Everything the print page draws, for the hunt's grown-up (or an example hunt)."""
    me = C.require_user()
    h = Hunts.own_hunt(hunt_id, me, write=False)
    if h is None:
        return C.fail("That hunt isn't yours, or it was deleted.")
    pack = _theme(h["theme"] or "")
    d = Game.hunt_dict(h)
    minutes = int(h["time_limit"] or 0) or 20
    return C.ok(hunt=d, treasures=[Game.treasure_dict(t) for t in Game.treasures(h)], mine=h["owner"] == me and not h["is_demo"],
                theme=ThemePacks.sheets(pack) if pack else None, sheet=run_sheet("", minutes, bool(h["calm"]), bool(d["teams"])))
