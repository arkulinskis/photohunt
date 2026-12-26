from anvil import *
from anvil.js import window

from ._anvil_designer import SchoolTemplate
from ... import router, state

AGES = [("little", "4 to 6"), ("middle", "6 to 8"), ("big", "9 to 12")]


class School(SchoolTemplate):
    """#school, hunts for classes and camps: animal groups, learning tasks to read before choosing, photos gone at the end of
    the day. Anybody may look; making one needs the teacher's own account."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = state.call("school_options") or {"subjects": [], "animals": []}
        self.subjects = r["subjects"]
        keys = [s["key"] for s in self.subjects]
        self.subject = args[0] if args and args[0] in keys else (keys[0] if keys else "")
        self.age = args[1] if len(args) > 1 and args[1] in dict(AGES) else "middle"
        self.groups_drop.items = [(state.plural(i, "group"), i) for i in range(1, 13)]
        self.groups_drop.selected_value = 4
        self.check_drop.items = [("I look at every picture", True), ("Every picture counts", False)]
        self.check_drop.selected_value = True
        state.set_control_attr(self.groups_drop, "aria-label", "Groups")
        state.set_control_attr(self.check_drop, "aria-label", "Checking pictures")
        self.animals_all = r["animals"]
        state.heading(self.title, 2)
        self.subject_panel.add_event_handler("x-cat", self._subject)
        self.age_panel.add_event_handler("x-cat", self._age)
        self._draw()

    def _draw(self):
        self.subject_panel.items = [{"key": s["key"], "label": s["label"], "on": s["key"] == self.subject} for s in self.subjects]
        self.age_panel.items = [{"key": k, "label": label, "on": k == self.age} for k, label in AGES]
        s = next((x for x in self.subjects if x["key"] == self.subject), None)
        if s:
            self.title.text = "%s, ages %s" % (s["label"], dict(AGES)[self.age])
            self.tasks_panel.items = [{"n": i + 1, "text": t} for i, t in enumerate(s["tasks"][self.age])]
        self._animals()

    def _animals(self):
        names = self.animals_all[:self.groups_drop.selected_value or 1]
        self.animals.text = "Your groups: %s." % ", ".join(names)

    @handle("groups_drop", "change")
    def groups_drop_change(self, **event_args):
        self._animals()

    def _subject(self, key, **event_args):
        self.subject = key
        self._draw()
        state.refocus(self.subject_panel, key)

    def _age(self, key, **event_args):
        self.age = key
        self._draw()
        state.refocus(self.age_panel, key)

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        if not state.me():
            router.remember_after(router.href("school", self.subject, self.age))
            router.go("auth", "signup")
            return
        r = state.call("create_school_hunt", self.subject, self.age, self.groups_drop.selected_value, self.check_drop.selected_value, window.PH.utcOffset())
        if r:
            state.toast("Ready. Print a card for each group.", "ok")
            router.go("print", r["hunt"]["id"])
