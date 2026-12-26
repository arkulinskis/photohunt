"""How long children's photos stay, and how they really go.

The promise the app makes (keep the words on the pages in step with this file):
  - a photo a child takes can be opened for 7 days after it was taken; in a school or camp hunt until the end of that day;
    longer only when the grown-up chose a later end in the album ("Keep them until ...");
  - after that nobody can open it, not even the grown-up: every address and every answer from the server checks the date;
  - the file itself is erased by whoever comes next: anything that opens the hunt (Game.finds) and every ordinary visit to
    PhotoHunt (sweep(), called from get_me, hunt_preview, get_hq and join). Anvil has no timer here, so on a day when
    nobody opens PhotoHunt the closed file waits for the next visitor. The pages say so.
There are no other copies: no thumbnails, the fingerprint of a find is never stored, copying a hunt never copies finds.

Photos from before this rule (delete_after empty) must not vanish unseen: their 30 days start when their grown-up next opens
Party HQ or the album (start_old), and the page tells them the date. A grown-up who never comes back: the photo goes one
year after it was taken (forgotten), like any photo whose time is up.
The grown-up's own photos of the treasures belong to the hunt and stay until the hunt or the treasure is deleted.
"""
import datetime as dt

from anvil.tables import app_tables
import anvil.tables.query as q

from . import common as C

DAYS = 7
OLD_DAYS = 30
FORGOTTEN_DAYS = 365   # photos from before the rule whose grown-up never came back, counted from the day they were taken
KEEP_DAYS = [30, 90, 180, 365]
SCHOOL_KEEP_DAYS = [7]
BATCH = 150


def offset(h):
    """Minutes the grown-up's clock is ahead of UTC (sent by the browser when the hunt was made)."""
    v = h["utc_offset"]
    return max(-14 * 60, min(14 * 60, int(v))) if v is not None else 0


def end_of_day(when, minutes):
    """Midnight at the end of `when`'s day on a clock that runs `minutes` ahead of UTC (at least an hour from now)."""
    local = when + dt.timedelta(minutes=minutes)
    midnight = dt.datetime(local.year, local.month, local.day, tzinfo=dt.timezone.utc) + dt.timedelta(days=1)
    return max(midnight - dt.timedelta(minutes=minutes), when + dt.timedelta(hours=1))


def due(h, taken=None):
    """When a photo taken now (or at `taken`) in this hunt goes."""
    taken = taken or C.now()
    end = end_of_day(taken, offset(h)) if h["school"] else taken + dt.timedelta(days=DAYS)
    keep = h["keep_until"]
    return max(end, keep) if keep is not None else end


def forgotten(f):
    """A photo from before the rule, a year old, that no grown-up came back for. Demo photos don't count."""
    return (f["delete_after"] is None and bool(f["photo_key"]) and not f["is_demo"] and f["created"] is not None
            and f["created"] <= C.now() - dt.timedelta(days=FORGOTTEN_DAYS))


def expired(f):
    return forgotten(f) if f["delete_after"] is None else f["delete_after"] <= C.now()


def erase(f):
    f.update(photo=None, photo_key=None, delete_after=None)


def sweep():
    """Erase photos whose time is up, in any hunt. Cheap when there is nothing to do. Returns how many went."""
    n = 0
    for f in app_tables.finds.search(delete_after=q.less_than_or_equal_to(C.now())):
        erase(f)
        n += 1
        if n >= BATCH:   # the rest goes with the next visit; nobody can open them meanwhile
            return n
    year_ago = C.now() - dt.timedelta(days=FORGOTTEN_DAYS)
    for f in app_tables.finds.search(delete_after=None, photo_key=q.not_(None), created=q.less_than_or_equal_to(year_ago)):
        if forgotten(f):
            erase(f)
            n += 1
            if n >= BATCH:
                return n
    for h in app_tables.hunts.search(invite_until=q.less_than_or_equal_to(C.now())):
        h.update(invite=None, invite_key=None, invite_until=None)
    return n


def start_old(h):
    """Give this hunt's photos from before the rule their date. Only call it while its grown-up is looking."""
    if h["is_demo"]:
        return
    old = [f for f in app_tables.finds.search(hunt=h, delete_after=None) if f["photo_key"]]
    if old:
        end = C.now() + dt.timedelta(days=OLD_DAYS)
        for f in old:
            f["delete_after"] = max(end, h["keep_until"]) if h["keep_until"] is not None else end
        h["photos_notice"] = end


def info(h, fs):
    """{"photos", "until" (when the first one goes), "old" (they are from before the rule), "keep"} for the pages."""
    dates = [f["delete_after"] for f in fs if f["photo_key"] and f["delete_after"] is not None]
    n = len([f for f in fs if f["photo_key"]])
    return {"photos": n, "until": C.iso(min(dates)) if dates else None, "old": bool(n and h["photos_notice"] is not None),
            "keep": C.iso(h["keep_until"]) if h["keep_until"] is not None and h["keep_until"] > C.now() else None,
            "keep_days": SCHOOL_KEEP_DAYS if h["school"] else KEEP_DAYS, "days": 0 if h["school"] else DAYS}


def keep(h, days):
    """The grown-up picks an end (days from now), or 0 = back to the normal rule."""
    allowed = SCHOOL_KEEP_DAYS if h["school"] else KEEP_DAYS
    if days and days not in allowed:
        return False
    h.update(keep_until=(C.now() + dt.timedelta(days=days)) if days else None, photos_notice=None)
    soon = C.now() + dt.timedelta(days=1)   # switching back never deletes on the spot
    for f in app_tables.finds.search(hunt=h):
        if f["photo_key"]:
            end = due(h, f["created"])
            f["delete_after"] = end if days else max(end, soon)
    return True
