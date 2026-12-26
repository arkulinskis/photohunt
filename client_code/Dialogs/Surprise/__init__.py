import anvil.server
from anvil import *

from ._anvil_designer import SurpriseTemplate
from ... import state


class Surprise(SurpriseTemplate):
    """Pick or write a surprise task for everybody who is playing. Closes with True when it was sent."""

    def __init__(self, hunt_id, **properties):
        super().__init__(**properties)
        self.hid = hunt_id
        r = state.call("surprise_ideas", hunt_id) or {"ideas": []}
        self.ideas = r["ideas"]
        self.key = self.ideas[0]["id"] if self.ideas else ""
        self.ideas_panel.add_event_handler("x-cat", self._pick)
        self._draw()

    def _draw(self):
        self.ideas_panel.items = [{"key": i["id"], "label": i["text"], "on": i["id"] == self.key} for i in self.ideas]

    def _pick(self, key, **event_args):
        self.key = key
        self.own_box.text = ""
        self._draw()
        state.refocus(self.ideas_panel, key)

    @handle("own_box", "change")
    def own_box_change(self, **event_args):
        if self.own_box.text and self.key:
            self.key = ""
            self._draw()

    @handle("send_button", "click")
    @handle("own_box", "pressed_enter")
    def send_button_click(self, **event_args):
        r = anvil.server.call("send_surprise", self.hid, self.key, (self.own_box.text or "").strip())
        if not r.get("ok"):
            self.message.text, self.message.visible = r.get("error") or "That didn't work.", True
            return
        self.raise_event("x-close-alert", value=True)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)
