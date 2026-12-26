from anvil import *

from ._anvil_designer import RunRowTemplate


class RunRow(RunRowTemplate):
    """A line of the party's run-sheet. item = {at, what, tip}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        for k in ("at", "what", "tip"):
            self.dom_nodes[k].textContent = self.item[k]
