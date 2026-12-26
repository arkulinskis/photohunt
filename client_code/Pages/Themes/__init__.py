import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import ThemesTemplate
from ... import lifetime, router, state

KEYS = ("pirates", "dinosaurs", "detectives")
WHO = {"pirates": "pirate", "dinosaurs": "dinosaur", "detectives": "detective"}


class Themes(ThemesTemplate):
    """#themes, the three theme packs (the paid extra): what the story is and the first card, for everybody; making one asks
    for the one-time unlock when payments are on. #themes/<key> opens with that pack chosen."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.key = ""
        r = state.call("theme_packs") or {"packs": []}
        for p in r["packs"]:
            self.dom_nodes["x_" + p["key"]].textContent = p["opening"]
            s = p["sample"][0]
            self.dom_nodes["r_" + p["key"]].textContent = "%s: %s" % (s["name"], s["riddle"])
        self.age_drop.items = [("Mostly 3 to 5 (short clues)", "little"), ("6 to 8 (riddles)", "middle"), ("9 to 12 (riddles)", "big")]
        self.age_drop.selected_value = "middle"
        state.set_control_attr(self.age_drop, "aria-label", "The children are")
        state.set_control_attr(self.name_box, "autocomplete", "off")
        self.setup.visible = False
        s = lifetime.status()
        self.price_box.visible = bool(s.get("gate") and not s.get("unlocked"))
        self.price.text = "All three packs and four extra photo book designs: %s once, no subscription. Everything else in PhotoHunt stays free." % ("$%g" % (s.get("price") or 9))
        for k in KEYS:
            getattr(self, "b_" + k).add_event_handler("click", self._pick)
            getattr(self, "b_" + k).tag = k
        if args and args[0] in KEYS:
            self._choose(args[0], scroll=False)

    def _pick(self, sender, **event_args):
        k = sender.tag
        if not state.me():
            router.remember_after("#themes/" + k)
            router.go("auth", "signup")
            return
        if not lifetime.gate("This theme party"):
            return
        self._choose(k)

    def _choose(self, k, scroll=True):
        self.key = k
        self.setup_title.text = "Your %s party" % WHO[k]
        self.setup.visible = bool(state.me())
        if scroll:
            anvil.js.get_dom_node(self.setup).scrollIntoView({"block": "center"})
            self.name_box.focus()

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        if not lifetime.gate("This theme party"):
            return
        self.go_button.enabled = False
        try:
            r = state.call("create_theme_hunt", self.key, self.age_drop.selected_value, (self.name_box.text or "").strip(), window.PH.utcOffset())
        finally:
            self.go_button.enabled = True
        if r:
            state.toast("Ready! Print the pack and hide the cards.", "ok")
            router.go("print", r["hunt"]["id"])
