import json

import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import AlbumTemplate
from ... import ph, router, state


class Album(AlbumTemplate):
    """#album/<id>, the party album: results with stickers, every treasure with each kid's snap of it, printable
    certificates (only shown when printing), when the photos go, saving them all, and "Delete kids' photos"."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.hid = args[0] if args else ""
        state.heading(self.title, 1)
        self._load()

    def _load(self):
        r: dict = {"ok": False}
        if self.hid:
            r = anvil.server.call("album", self.hid)
        self.gone.visible = not r.get("ok")
        self.main.visible = bool(r.get("ok"))
        if not r.get("ok"):
            return
        h, mine = r["hunt"], r["mine"]
        self.h = h
        self.title.text = "%s: the album" % h["title"]
        when = h.get("finished") or h.get("started") or h.get("created")
        self.sub.text = "%s · %s · %s" % (state.short_date(when) if when else "Not played yet", state.plural(len(r["players"]), "player"),
                                         state.plural(r["photos"], "photo"))
        self.results_panel.items = r["players"]
        self.dom_nodes["results_head"].textContent = "Everybody who played" if r["quiet"] else "Who lit the most candles"
        self._keep(r, mine)
        state.set_attr(self.book_link, "href", router.href("book", h["id"]))
        self.book_link.visible = bool(r["players"])
        self.no_players.visible = not r["players"]
        self.treasures_panel.items = r["treasures"]
        date = state.short_date(when) + " " + (when or "")[:4] if when else ""
        self.certs_panel.items = [dict(p, _hunt=h["title"], _date=date) for p in r["players"]]
        self.print_button.visible = bool(r["players"])
        self.wipe_button.visible = mine and r["photos"] > 0
        self.make_button.visible = not mine
        state.set_attr(self.back_link, "href", router.href("hunt", h["id"]))
        state.set_attr(self.show_link, "href", router.href("show", h["id"]))
        self.show_link.visible = bool(r["players"])

    def _keep(self, r, mine):
        """When the children's photos go, and the two ways to keep them: download, or a later date the grown-up picks."""
        info = r.get("info") or {}
        self.r = r
        self.keep_box.visible = mine and info.get("photos", 0) > 0
        if not self.keep_box.visible:
            return
        day = str(window.PH.longDate(info["until"])) if info.get("until") else ""
        if info.get("keep"):
            self.keep_title.text = "You keep these photos until %s" % window.PH.longDate(info["keep"])
            self.keep_text.text = "After that day nobody can open them. Download them if you want them for longer."
        elif info.get("old"):
            self.keep_title.text = "New: children's photos no longer stay for ever"
            self.keep_text.text = ("These photos are from before the change, so you have until %s. Download them, or pick a later date." % day)
        else:
            self.keep_title.text = "These photos are deleted from %s" % (day if info["days"] else "midnight, " + day)
            self.keep_text.text = ("PhotoHunt keeps children's photos for %d days. Download them, or pick a later date." % info["days"]) if info["days"] else (
                "Pictures from a class or camp go at the end of the day. Download them now, or keep them for one week.")
        names = {7: "Keep them for one week", 30: "Keep them for 30 days", 90: "Keep them for 3 months", 180: "Keep them for 6 months", 365: "Keep them for one year"}
        self.keep_drop.items = [("Keep them longer...", -1)] + [(names[d], d) for d in info["keep_days"]] + ([("Back to the normal rule", 0)] if info.get("keep") else [])
        self.keep_drop.selected_value = -1
        state.set_control_attr(self.keep_drop, "aria-label", "Keep them longer")

    @handle("keep_drop", "change")
    def keep_drop_change(self, **event_args):
        d = self.keep_drop.selected_value
        if d is None or d < 0:
            return
        if state.call("keep_photos", self.hid, d):
            state.toast("Saved. The new date is on this page.", "ok")
        self._load()

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        rows = [{"url": ph.photo_url(f["photo_key"], f["art"]), "name": "%s - %s" % (f["player"], t["name"])}
                for t in self.r["treasures"] for f in t["finds"] if f["photo_key"] or f["art"]]
        self.save_button.enabled, self.save_button.text = False, "Packing..."
        try:
            d = json.loads(str(window.PH.savePhotos(json.dumps(rows), "%s photos" % self.h["title"])))
            state.toast("%s saved to your downloads%s" % (state.plural(d["saved"], "photo"), (", %d could not be opened" % d["missing"]) if d["missing"] else ""), "ok")
        except Exception as e:
            state.toast(ph.err_text(e), "error")
        finally:
            self.save_button.enabled, self.save_button.text = True, "Download all photos"

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        root = window.document.documentElement
        if root is not None:
            root.classList.add("ph-print-certs")
        window.print()
        if root is not None:
            root.classList.remove("ph-print-certs")

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        r = state.call("copy_hunt", self.hid)
        if r:
            router.go("hunt", r["hunt"]["id"])

    @handle("wipe_button", "click")
    def wipe_button_click(self, **event_args):
        if confirm("Every photo the kids took in this hunt is deleted. The results and stickers stay.",
                   title="Delete the kids' photos?", buttons=[("Cancel", False), ("Delete photos", True)]):
            r = state.call("delete_kid_photos", self.hid)
            if r:
                state.toast("Deleted %s" % state.plural(r["deleted"], "photo"), "ok")
                self._load()
