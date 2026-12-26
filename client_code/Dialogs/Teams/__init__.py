import anvil.server
from anvil import *

from ._anvil_designer import TeamsTemplate
from ... import state


class Teams(TeamsTemplate):
    """Make or change the relay teams of a hunt from how many children there are of each age. Closes with the hunt dict."""

    def __init__(self, hunt, **properties):
        super().__init__(**properties)
        self.h = hunt
        members = [m["band"] for t in hunt.get("teams") or [] for m in t["members"]]
        for band, box, what in (("little", self.little_drop, "Children aged 3 to 5"), ("middle", self.middle_drop, "Children aged 6 to 8"),
                                ("big", self.big_drop, "Children aged 9 to 12")):
            box.items = [(str(i), i) for i in range(0, 13)]
            box.selected_value = members.count(band) if members else {"little": 3, "middle": 0, "big": 3}[band]
            state.set_control_attr(box, "aria-label", what)
        self.teams_drop.items = [("Choose for me", 0)] + [(str(i), i) for i in range(1, 13)]
        self.teams_drop.selected_value = len(hunt.get("teams") or [])
        state.set_control_attr(self.teams_drop, "aria-label", "Phones or tablets")
        self.off_button.visible = bool(hunt.get("teams")) and not hunt.get("school")
        self._sum()

    def _counts(self):
        return self.little_drop.selected_value, self.middle_drop.selected_value, self.big_drop.selected_value

    @handle("little_drop", "change")
    @handle("middle_drop", "change")
    @handle("big_drop", "change")
    @handle("teams_drop", "change")
    def _sum(self, **event_args):
        c = self._counts()
        n = sum(c)
        k = min(self.teams_drop.selected_value or max(1, int(n / 3.0 + .5)), max(1, n // 2))
        if n < 2:
            self.sum.text = "A relay needs at least two children."
            return
        low, more = n // k, n % k
        size = "%d" % low if not more else "%d or %d" % (low, low + 1)
        mixed = len([x for x in c if x]) > 1
        self.sum.text = "%s, %s children each. %s" % (state.plural(k, "team"), size, "The older ones are spread over the teams." if mixed else "Everybody takes turns reading and finding.")

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        a, b, c = self._counts()
        self._send(["little"] * a + ["middle"] * b + ["big"] * c or ["little"])

    @handle("off_button", "click")
    def off_button_click(self, **event_args):
        self._send([])

    def _send(self, bands):
        r = anvil.server.call("set_teams", self.h["id"], bands, self.teams_drop.selected_value)
        if not r.get("ok"):
            self.message.text, self.message.visible = r.get("error") or "That didn't work.", True
            return
        self.raise_event("x-close-alert", value=r["hunt"])

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)
