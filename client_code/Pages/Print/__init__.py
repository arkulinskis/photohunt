import anvil.server
from anvil import *

from ._anvil_designer import PrintTemplate
from ... import router, sheets, state


class Print(PrintTemplate):
    """#print/<hunt>, everything of a hunt on paper: QR card, team cards, theme pack, paper hunt or bingo cards, the party on
    one page, the invitation. #print/<hunt>/<group> opens with only that group on."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.hid = args[0] if args else ""
        self.groups: list = []
        self.on: set = set()
        state.heading(self.title, 1)
        self.groups_panel.add_event_handler("x-cat", self._toggle)
        d: dict = {"ok": False}
        if self.hid:
            d = anvil.server.call("print_pack", self.hid)
        self.gone.visible = not d.get("ok")
        self.main.visible = bool(d.get("ok"))
        if not d.get("ok"):
            return
        h = d["hunt"]
        inv = anvil.server.call("get_my_invite", self.hid) if d["mine"] else {}
        self.groups = sheets.party(d, inv["invite"] if inv.get("saved") else None)
        self.title.text = "Print: %s" % h["title"]
        state.set_attr(self.back_link, "href", router.href("hunt", h["id"]))
        state.set_attr(self.live_link, "href", router.href("live", h["id"]))
        self.live_link.visible = d["mine"]
        keys = [k for k, _l, _s in self.groups]
        want = args[1] if len(args) > 1 else ""
        self.on = {want} if want in keys else set(keys)
        self._draw()

    def _draw(self):
        self.groups_panel.items = [{"key": k, "label": label, "count": len(s), "on": k in self.on} for k, label, s in self.groups]
        rows = [x for k, _l, s in self.groups if k in self.on for x in s]
        n = sheets.show(self.dom_nodes["paper"], rows)
        self.sub.text = state.plural(int(n), "sheet") if rows else "Pick at least one kind of sheet."
        self.print_button.enabled = bool(rows)

    def _toggle(self, key, **event_args):
        self.on ^= {key}
        self._draw()
        state.refocus(self.groups_panel, key)

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        sheets.print_all(self.dom_nodes["paper"])
