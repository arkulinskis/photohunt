"""Paper: builds the lists of sheets that theme/assets/ph-print.js draws, shows them and prints them.

    sheets.show(node, list)     draw the sheets into a DOM node (loads the print engine first)
    sheets.print_all(node)      print what is shown there, one sheet per page
    sheets.party(pack, invite)  every sheet of a hunt, by group: [(key, label, [sheets])]   (pack = server print_pack)
"""
import json

from anvil.js import window

from . import ph


def engine():
    window.PH.load("print")


def show(node, rows):
    engine()
    return window.PH.sheets(node, json.dumps(rows))


def print_all(node):
    window.PH.printSheets(node)


def site():
    return str(window.location.host)


def _item(t, kind):
    """One line of the paper hunt. A voice hunt keeps its secret: the clue, not the picture."""
    task = t["kind"] == "task"
    secret = kind == "voice" and not task
    text = (t.get("clue") or t["name"]) if (task or secret) else t["name"]
    img = None if (task or secret) else ph.photo_url(t.get("photo_key"), t.get("art"))
    return {"text": text, "img": img or ""}


def theme_sheets(pack, band):
    """The whole theme pack: story, hiding list, eight cards on four pages, map, picture in pieces with badges, diploma."""
    return ([("cards", "Clue cards", [{"type": "clue", "pack": pack, "i": i, "band": band} for i in (0, 2, 4, 6)]),
             ("story", "Story and hiding list", [{"type": "story", "pack": pack}, {"type": "hide", "pack": pack}]),
             ("map", "The map", [{"type": "map", "pack": pack, "band": band}]),
             ("pieces", "Puzzle and badges", [{"type": "picture", "pack": pack}]),
             ("diploma", "Diploma", [{"type": "diploma", "pack": pack, "name": ""}])])


def invite_sheet(inv, theme=""):
    when = str(window.PH.dayName(inv.get("date") or "")) if inv.get("date") else ""
    if inv.get("time"):
        when = (when + ", " + inv["time"]).strip(", ")
    return {"type": "invite", "theme": theme, "headline": inv.get("headline", ""), "when": when, "place": inv.get("place", ""),
            "note": inv.get("note", ""), "teaser": inv.get("teaser", ""), "url": ph.app_url("#invite/" + inv["key"]) if inv.get("key") else ""}


def run_sheets(title, sub, rows, prep, theme="", stop=""):
    out = [{"type": "run", "theme": theme, "title": title, "sub": sub, "rows": rows}]
    if prep:
        out.append({"type": "prep", "theme": theme, "items": prep, "stop": stop})
    return out


def team_sheets(teams, code="", school=False, theme=""):
    return [{"type": "team", "theme": theme, "team": t, "school": school,
             "url": ph.app_url("#join/%s/%s" % (code, t["key"])) if code else ""} for t in teams]


def photo_line(h):
    """The photo promise in one sentence, for paper and pages."""
    if h.get("school"):
        return "Pictures the children take are deleted at the end of the day."
    if h.get("keeps"):
        return "The grown-up of this hunt chose to keep the pictures a little longer."
    return "Pictures the children take are deleted after 7 days."


def party(d, invite=None):
    h, ts, theme = d["hunt"], d["treasures"], d.get("theme")
    tk = h.get("theme") or ""
    out = [("qr", "QR card", [{"type": "qr", "theme": tk, "title": h["title"], "url": ph.join_url(h["code"]), "site": site(),
                               "code": h["code"], "days": photo_line(h)}])]
    if h.get("teams"):
        out.append(("teams", "Team cards", team_sheets(h["teams"], h["code"], bool(h.get("school")), tk)))
    if theme:
        out += theme_sheets(theme, "little" if any("l" == str(t.get("task_id") or "")[3:4] for t in ts) else "big")
    items = [_item(t, h["kind"]) for t in ts]
    pics = [i for i in items if i["img"]]
    if h["kind"] == "bingo" and len(pics) >= 4:
        cols = 3 if len(pics) >= 9 else 2
        n = 9 if cols == 3 else (6 if len(pics) >= 6 else 4)
        out.append(("bingo", "Bingo cards", [{"type": "bingo", "title": h["title"], "cols": cols, "items": pics[:n], "seed": s * 7919} for s in (1, 2, 3, 4)]))
    elif items and not theme:
        pages = [items[i:i + 10] for i in range(0, len(items), 10)]
        out.append(("paper", "Paper hunt", [{"type": "tasks", "theme": tk, "title": h["title"] if not i else h["title"] + ", page %d" % (i + 1), "items": p,
                                             "foot": "For a hunt without screens, or when the battery is empty."} for i, p in enumerate(pages)]))
    if not h.get("school"):
        out.append(("run", "Party on one page", run_sheets("The party on one page", "Times count from the first guest. Move them as you like.", d["sheet"], [], tk)))
    if invite:
        out.append(("invite", "Invitation", [invite_sheet(invite, tk)]))
    return out
