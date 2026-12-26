import random

import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import PlanTemplate
from ... import ph, router, sheets, state

AGES = [("little", "3 to 5"), ("middle", "6 to 8"), ("big", "9 to 12"), ("mixed", "Mixed ages")]
PLACES = [("home", "At home"), ("park", "Park or garden"), ("rain", "Indoors, it rains")]
MOODS = [("lively", "Lively"), ("calm", "Calm")]
START = {"age": "middle", "children": 8, "readers": 4, "place": "home", "calm": False, "start": "", "seed": 1}


class Plan(PlanTemplate):
    """#plan, "Party in ten minutes": four answers, and the whole party is there (tasks, relay teams, run-sheet, what to
    put ready). Anybody can plan and print. "Make this hunt" needs an account: a guest's plan waits in this browser and
    #plan/make bakes it right after signing up."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.p: dict = dict(START, seed=random.randint(1, 9999))
        self.name: str = ""
        waiting = ph.load_plan()
        if waiting:
            self.p.update({k: waiting[k] for k in START if k in waiting})
            self.name = waiting.get("name") or ""
        self.plan: dict = {}
        self.count_drop.items = [(str(i), i) for i in range(1, 31)]
        state.set_control_attr(self.count_drop, "aria-label", "How many children")
        state.set_control_attr(self.readers_drop, "aria-label", "How many can read")
        state.set_control_attr(self.start_box, "type", "time")
        state.set_control_attr(self.start_box, "aria-label", "Party starts at")
        state.set_control_attr(self.name_box, "autocomplete", "off")
        state.heading(self.title, 2)
        state.live(self.sum)
        self.start_box.text, self.name_box.text = self.p["start"], self.name
        self.age_panel.add_event_handler("x-cat", self._age)
        self.place_panel.add_event_handler("x-cat", self._place)
        self.calm_panel.add_event_handler("x-cat", self._mood)
        self.make_button.text = "Make this hunt" if state.me() else "Make this hunt, it's free"
        self.go_note.text = "" if state.me() else "You need a free account to make it, so only you can see the photos. Printing works without one."
        self.go_note.visible = bool(self.go_note.text)
        self._draw()
        if args and args[0] == "make" and state.me() and waiting:
            self._make()
        elif args:
            router.replace("plan")

    def _draw(self):
        p = self.p
        self.age_panel.items = [{"key": k, "label": label, "on": k == p["age"]} for k, label in AGES]
        self.place_panel.items = [{"key": k, "label": label, "on": k == p["place"]} for k, label in PLACES]
        self.calm_panel.items = [{"key": k, "label": label, "on": (k == "calm") == p["calm"]} for k, label in MOODS]
        self.count_drop.selected_value = p["children"]
        p["readers"] = min(p["readers"], p["children"])
        self.readers_drop.items = [(str(i), i) for i in range(0, p["children"] + 1)]
        self.readers_drop.selected_value = p["readers"]
        self.readers_field.visible = p["age"] == "mixed"
        self.place_note.text = {"home": "Every task works in ordinary rooms.", "park": "Rain on the day? One tap turns every task into an indoor one.",
                                "rain": "Tasks that burn energy without needing much room."}[p["place"]]
        self.calm_note.text = ("No clock, no ranking, soft sounds, one clear thing at a time, and a quiet place on every tablet."
                               if p["calm"] else "A friendly race with a clock, confetti and an award for everybody.")
        r = state.call("party_plan", dict(p))
        if not r:
            return
        pl = self.plan = r["plan"]
        self.title.text = pl["title"]
        bits = [state.plural(pl["children"], "child", "children"), state.plural(len(pl["tasks"]), "task"),
                state.plural(len(pl["teams"]), "team") if pl["teams"] else "no teams", "about %d minutes of hunting" % pl["minutes"]]
        self.sum.text = " · ".join(bits)
        self.teams_panel.items = pl["teams"]
        self.teams_sec.visible = bool(pl["teams"])
        self.tasks_panel.items = [{"n": i + 1, "text": t["text"], "extra": ("%d seconds" % t["timer"]) if t["timer"] else ("photo" if t["proof"] == "photo" else "")}
                                  for i, t in enumerate(pl["tasks"])]
        self.run_panel.items = pl["sheet"]
        ul = self.dom_nodes["prep"]
        ul.textContent = ""
        for line in pl["prep"]:
            li = window.document.createElement("li")
            li.textContent = line
            ul.appendChild(li)

    def _set(self, panel, key, **values):
        self.p.update(values)
        self._draw()
        state.refocus(panel, key)

    def _age(self, key, **event_args):
        self._set(self.age_panel, key, age=key)

    def _place(self, key, **event_args):
        self._set(self.place_panel, key, place=key)

    def _mood(self, key, **event_args):
        self._set(self.calm_panel, key, calm=key == "calm")

    @handle("count_drop", "change")
    def count_drop_change(self, **event_args):
        self.p.update(children=self.count_drop.selected_value)
        self._draw()

    @handle("readers_drop", "change")
    def readers_drop_change(self, **event_args):
        self.p.update(readers=self.readers_drop.selected_value)
        self._draw()

    @handle("start_box", "change")
    @handle("start_box", "lost_focus")
    def start_box_change(self, **event_args):
        t = self.start_box.text or ""
        if t != self.p["start"]:
            self.p["start"] = t
            self._draw()

    @handle("shuffle_button", "click")
    def shuffle_button_click(self, **event_args):
        self.p["seed"] = self.p["seed"] % 9999 + 1
        self._draw()

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        pl = self.plan
        if not pl:
            return
        rows = sheets.run_sheets(pl["title"], self.sum.text, pl["sheet"], pl["prep"])
        rows.append({"type": "tasks", "title": "The hunt on paper", "items": [{"text": t["text"]} for t in pl["tasks"]]})
        rows += sheets.team_sheets(pl["teams"])
        node = self.dom_nodes["paper"]
        sheets.show(node, rows)
        sheets.print_all(node)

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        if not state.me():
            ph.save_plan(dict(self.p, name=(self.name_box.text or "").strip()))
            router.remember_after("#plan/make")
            router.go("auth", "signup")
            return
        self._make()

    def _make(self):
        self.make_button.enabled = False
        try:
            r = state.call("create_party", dict(self.p), (self.name_box.text or "").strip(), window.PH.utcOffset())
        finally:
            self.make_button.enabled = True
        ph.save_plan(None)
        if r:
            state.toast("Your party is ready. Print what you need, then show the QR code.", "ok")
            router.go("print", r["hunt"]["id"])
        else:
            router.replace("plan")
