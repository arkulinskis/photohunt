from anvil import *

from ._anvil_designer import PlanTaskTemplate


class PlanTask(PlanTaskTemplate):
    """One task of a planned hunt, to read. item = {n, text, extra}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        t = self.item
        self.dom_nodes["n"].textContent = str(t["n"])
        self.dom_nodes["text"].textContent = t["text"]
        self.dom_nodes["extra"].textContent = t.get("extra") or ""
