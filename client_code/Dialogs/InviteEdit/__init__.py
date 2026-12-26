import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import InviteEditTemplate
from ... import ph, router, state


class InviteEdit(InviteEditTemplate):
    """Write an invitation with the hunt's first clue: a page behind a link nobody can guess, and a sheet to print. The page
    closes by itself at the end of the party day."""

    def __init__(self, hunt, invite, saved, **properties):
        super().__init__(**properties)
        self.h, self.saved = hunt, saved
        self.boxes = {"headline": self.headline_box, "date": self.date_box, "time": self.time_box, "place": self.place_box,
                      "note": self.note_box, "teaser": self.teaser_box}
        for k, box in self.boxes.items():
            box.text = invite.get(k) or ""
        state.set_control_attr(self.date_box, "type", "date")
        state.set_control_attr(self.place_box, "autocomplete", "off")
        state.set_control_attr(self.link_box, "readonly", "readonly")
        state.set_attr(self.print_link, "href", router.href("print", hunt["id"], "invite"))
        self._link(invite if saved else None)

    def _link(self, invite):
        self.link_part.visible = bool(invite)
        self.save_button.text = "Save the changes" if invite else "Make the invitation"
        if invite:
            url = ph.app_url("#invite/" + invite["key"])
            self.link_box.text = url
            state.set_attr(self.see_link, "href", url)
            self.until.text = "The page closes at the end of %s, and what you wrote is erased then." % window.PH.dayName(invite["date"])

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        r = anvil.server.call("save_invite", self.h["id"], {k: box.text or "" for k, box in self.boxes.items()})
        self.message.visible = not r.get("ok")
        if not r.get("ok"):
            self.message.text = r.get("error") or "That didn't work."
            return
        self._link(r["invite"])
        state.toast("The invitation is ready to send", "ok")

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        try:
            window.navigator.clipboard.writeText(self.link_box.text)
            state.toast("Link copied", "ok")
        except Exception:
            state.control(self.link_box).select()
            state.toast("Select the link and copy it.")

    @handle("stop_button", "click")
    def stop_button_click(self, **event_args):
        if state.call("close_invite", self.h["id"]):
            self._link(None)
            state.toast("The link no longer opens.")

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=True)
