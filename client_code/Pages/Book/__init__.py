import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import BookTemplate
from ... import lifetime, ph, router, sheets, state

THANKS = "Thank you for coming, {name}! It was a better party with you."
PER_PAGE = 9


class Book(BookTemplate):
    """#book/<hunt>, the photo book: a cover and a thank-you page per player with that player's own photos. Drawn and printed
    in the browser; the words stay in this browser too."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.hid = args[0] if args else ""
        self.designs_panel.add_event_handler("x-cat", self._design)
        self.pages_panel.add_event_handler("x-cat", self._page)
        r: dict = {"ok": False}
        if self.hid:
            r = anvil.server.call("album", self.hid)
        self.gone.visible = not r.get("ok")
        self.main.visible = bool(r.get("ok"))
        if not r.get("ok"):
            return
        self.r, self.h = r, r["hunt"]
        self.designs = (state.call("book_designs") or {"designs": []})["designs"]
        self.look = next((d["key"] for d in self.designs if d["key"] == self.h.get("theme") and not d["locked"]), "milk")
        self.off: set = set()
        saved = ph.load_book(self.hid)
        name, age = self.h.get("birthday_name"), self.h.get("birthday_age")
        self.title_box.text = saved.get("title") or (("%s turned %d" % (name, age)) if name and age else self.h["title"])
        self.thanks_box.text = saved.get("thanks") or THANKS
        state.set_attr(self.back_link, "href", router.href("album", self.hid))
        info = r.get("info") or {}
        self.until.text = ("The photos are here until %s. Print the book or save it as a PDF before that." % window.PH.longDate(info["until"])) if info.get("until") else ""
        self.until.visible = bool(self.until.text)
        self._draw()

    def _draw(self):
        self.designs_panel.items = [{"key": d["key"], "label": d["name"] + (" (part of the unlock)" if d["locked"] else ""), "on": d["key"] == self.look} for d in self.designs]
        ps = self.r["players"]
        self.pages_panel.items = [{"key": "cover", "label": "Cover", "on": "cover" not in self.off}] + [
            {"key": p["id"], "label": p["name"], "on": p["id"] not in self.off} for p in ps]
        look = next(d for d in self.designs if d["key"] == self.look)
        when = self.h.get("finished") or self.h.get("started") or self.h.get("created")
        total = len(self.r["treasures"])
        thanks = self.thanks_box.text or ""
        rows = []
        if "cover" not in self.off:
            rows.append({"type": "bookcover", "look": look, "flavour": self.h["flavour"], "total": min(max(total, 1), 12), "title": self.title_box.text or self.h["title"],
                         "when": str(window.PH.longDate(when)) if when else "", "thanks": "A hunt with %s" % state.plural(len(ps), "team" if self.h.get("teams") else "player")})
        for p in ps:
            if p["id"] in self.off:
                continue
            shots = [{"url": ph.photo_url(f["photo_key"], f["art"]), "name": t["name"]} for t in self.r["treasures"] for f in t["finds"]
                     if f["pid"] == p["id"] and (f["photo_key"] or f["art"])]
            n = p["found"]
            line = ("did %s" % state.plural(n, "task")) if self.r.get("quiet") else "lit %d of %s" % (n, state.plural(total, "candle"))
            for i in range(0, max(1, len(shots)), PER_PAGE):
                last = i + PER_PAGE >= len(shots)
                rows.append({"type": "book", "look": look, "who": {"topper": p["topper"], "colour": p["colour"], "name": p["name"]}, "line": line,
                             "photos": shots[i:i + PER_PAGE], "thanks": thanks.replace("{name}", p["name"]) if last else "",
                             "award": p.get("award") if last else None, "empty": "A great hunter, camera off."})
        self.print_button.enabled = bool(rows)
        sheets.show(self.dom_nodes["paper"], rows)

    def _design(self, key, **event_args):
        d = next((x for x in self.designs if x["key"] == key), None)
        if d and d["locked"]:
            if not lifetime.gate("This photo book design"):
                return
            self.designs = (state.call("book_designs") or {"designs": self.designs})["designs"]
        self.look = key
        self._draw()
        state.refocus(self.designs_panel, key)

    def _page(self, key, **event_args):
        self.off ^= {key}
        self._draw()
        state.refocus(self.pages_panel, key)

    @handle("title_box", "lost_focus")
    @handle("title_box", "pressed_enter")
    @handle("thanks_box", "lost_focus")
    def words_change(self, **event_args):
        ph.save_book(self.hid, {"title": self.title_box.text or "", "thanks": self.thanks_box.text or ""})
        self._draw()

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        self.words_change()
        sheets.print_all(self.dom_nodes["paper"])
