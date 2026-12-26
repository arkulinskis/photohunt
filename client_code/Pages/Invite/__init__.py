import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import InviteTemplate
from ... import state


class Invite(InviteTemplate):
    """#invite/<key>, the page behind an invitation link: the party facts the grown-up typed and the first clue. It closes at
    the end of the party day. No guest list and nothing to fill in."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = anvil.server.call("open_invite", args[0] if args else "")
        ok = bool(r.get("ok"))
        self.closed.visible, self.main.visible = not ok, ok
        if not ok:
            self.why.text = r.get("error") or ""
            return
        v = r["invite"]
        state.heading(self.headline, 1)
        self.cake.flavour = v.get("flavour") or "strawberry"
        self.headline.text = v["headline"]
        when = str(window.PH.dayName(v.get("date") or ""))
        self.dom_nodes["when"].textContent = ", ".join(x for x in (when, v.get("time")) if x)
        self.dom_nodes["where"].textContent = v.get("place") or ""
        self.where_row.visible = bool(v.get("place"))
        self.note.text = v.get("note") or ""
        self.note.visible = bool(self.note.text)
        self.teaser.text = self.voice.text = v["teaser"]
        self.until.text = "This page closes at the end of the party day."
