import json

from anvil import *
from anvil.js import window

from ._anvil_designer import TeamCardTemplate


class TeamCard(TeamCardTemplate):
    """A relay team: its animal and who does what (pictures, no names). item = a team from Game.teams_public."""

    def __init__(self, **properties):
        super().__init__(**properties)
        t = self.item
        self.topper.topper, self.topper.colour = t["topper"], t["colour"]
        if t["members"]:
            window.PH.crew(self.dom_nodes["crew"], json.dumps(t["members"]))
        else:
            self.dom_nodes["crew"].innerHTML = "<li>One grown-up walks with this group</li>"
