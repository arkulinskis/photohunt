import anvil.js
import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import PlayTemplate
from ... import kidview, ph, router, state


def _ordinal(n):
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


class Play(PlayTemplate):
    """#play/<token>, the kids' screen (no header or footer). Phases from the server:
    lobby (wait for the grown-up's Start), ready (press Go: your own clock), hunt (the cake + a tile per treasure;
    a tile opens Dialogs/Find), done (blow out the candles, stickers, results). Asks the server every 3 seconds
    and counts the clock down in between."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.token = args[0] if args else ""
        self.st: dict = {}
        self.phase = ""
        self._poll = 0
        self._shown = False
        self._tick = 0
        self._left = -1
        self._busy = False
        self._celebrated = False
        self._blowing = False   # the kid pressed Blow out the candles (the refresh keeps that screen)
        self._tiles_sig = ""
        self._one = ""          # calm: the treasure on the screen
        self._seen_bonus: set = set()
        self.quiet_box.visible = False
        self.my_calm = bool(ph.calm_here())   # this tablet's own switch, for one child in a lively party
        self._bingos = -1   # photo bingo: lines already celebrated (-1 = not drawn yet)
        self.tiles_panel.add_event_handler("x-open", self._open)
        self._level = anvil.js.report_exceptions(self._on_level)
        self._blown_cb = anvil.js.report_exceptions(self._blown)
        r: dict = {"ok": False, "error": "This link has no game in it."}
        if self.token:
            r = anvil.server.call("play_state", self.token)
        if not r.get("ok"):
            self._gone(r.get("error") or "")
            return
        self.gone_box.visible = False
        self._draw(r, True)
        self._mute_draw()

    def _gone(self, msg):
        self.game_box.visible = False
        self.gone_box.visible = True
        self.gone_text.text = msg + " Ask a grown-up for the hunt's code."
        ph.forget_game(token=self.token)

    # ---- polling and the clock
    @handle("", "show")
    def form_show(self, **event_args):
        self._shown = True
        if self.st and not self._poll:
            self._poll = window.setInterval(self._refresh, 3000)
            self._tick = window.setInterval(self._count, 1000)

    @handle("", "hide")
    def form_hide(self, **event_args):
        self._shown = False
        if self._poll:
            window.clearInterval(self._poll)
            window.clearInterval(self._tick)
            self._poll = self._tick = 0
        window.PH.blowStop()
        window.PH.setCalm(False)

    def _refresh(self):
        if self._busy or not self._shown:
            return
        try:
            r = anvil.server.call_s("play_state", self.token)
        except Exception:
            return
        if r.get("ok"):
            self._draw(r)
        else:
            self._gone(r.get("error") or "")

    def _count(self):
        if self.phase != "hunt" or self._left < 0:
            return
        if self._left > 0:
            self._left -= 1
        self.clock.text = ph.clock(self._left)
        self.clock.role = ["play-clock"] + (["hurry"] if self._left <= 30 else [])
        if 0 < self._left <= 5:
            ph.sfx("tick")
        if self._left == 0:
            self._refresh()

    # ---- drawing
    def _draw(self, r, first=False):
        self.st = r
        p, h = r["player"], r["hunt"]
        phase = r["phase"]
        self.calm = bool(h.get("calm") or self.my_calm)
        quiet = bool(h.get("quiet") or self.calm)
        window.PH.setCalm(self.calm)
        self.root.classes.update({"pn-calm": self.calm})
        self.calm_button.visible = phase != "done" and not h.get("calm")
        self.calm_button.role = ["btn", "btn-sm", "ic-leaf", "pn-calm-btn"] + (["on"] if self.my_calm else [])
        state.set_control_attr(self.calm_button, "aria-pressed", "true" if self.my_calm else "false")
        self._relay(r.get("relay") if phase == "hunt" else None)
        if phase != "hunt":
            self.quiet_box.visible = False
        self.me_topper.topper, self.me_topper.colour = p["topper"], p["colour"]
        self.me_name.text = p["name"]
        self.count.text = "%d of %d" % (r["found"], r["total"])
        left = r.get("seconds_left")
        if left is not None and phase == "hunt" and not self.calm:
            self._left = left
            self.clock.text = ph.clock(left)
            self.clock.visible = True
        else:
            self._left = -1
            self.clock.visible = False
        self.cake.flavour, self.cake.total = h["flavour"], r["total"]
        self.cake.lit = r["found"]
        together = h["win_style"] == "together"
        self.intro_voice.voice_key = h.get("intro_key") or ""
        self.intro_voice.text = h.get("message") or ""
        self.intro_voice.visible = phase in ("lobby", "ready") and bool(h.get("intro_key") or h.get("message"))
        self.go_button.visible = phase == "ready"
        blowing = phase == "done" and self._blowing and not self.cake.blown
        self.blow_button.visible = False
        self.tap_button.visible = blowing
        self.level_box.visible = blowing
        self.tiles_box.visible = phase == "hunt"
        self.stickers_box.visible = phase == "done"
        self.award_box.visible = phase == "done" and any(t.get("me") and t.get("award") for t in r["team"])
        self.after_box.visible = phase == "done"
        team = [dict(t, _show_rank=(phase == "done" and not together and not quiet), _total=r["total"] if not (together or quiet) else 0,
                     _show_found=phase != "lobby" and not quiet) for t in r["team"]]
        self.team_panel.items = team
        self.team_box.visible = (len(team) > 1 or phase == "lobby") and not (quiet and phase == "hunt")
        self.headline.text, self.subline.text = kidview.words(phase, dict(h, calm=self.calm), r["total"], (r.get("bingo") or {}).get("count", 0))
        if phase == "lobby":
            self.team_title.text = "Who's here"
        elif phase == "ready":
            self.team_title.text = "Also playing"
        elif phase == "pause":
            self.team_title.text = "Also resting"
        elif phase == "hunt" and r.get("bingo"):
            self.team_title.text = "Team" if together else "Also playing"
            self._tiles(r)
        elif phase == "hunt":
            self.team_title.text = "Team" if together else "The race"
            self._tiles(r)
        else:
            self._done(r, together)
        if phase != self.phase:
            old = self.phase
            self.phase = phase
            if not first and old in ("lobby", "ready") and phase == "hunt":
                self._start_show(h)
            elif first and phase == "hunt" and r["found"] == 0:
                pass
        if first:
            self.phase = phase

    def _tiles(self, r):
        bonus = {t["id"] for t in r["treasures"] if t.get("bonus")}
        if bonus - self._seen_bonus and self.phase == "hunt":
            state.toast("Surprise! There is a new task for everybody.", "ok")
            ph.sfx("tada")
        self._seen_bonus = bonus
        rows = r["treasures"]
        self.calm_row.visible = self.calm
        one = None
        if self.calm and not r.get("bingo"):   # one clear thing at a time
            todo = [t for t in rows if t["state"] in ("todo", "rejected")]
            one = next((t for t in todo if t["id"] == self._one), todo[0] if todo else None)
            self._one = one["id"] if one else ""
        self.other_button.visible = one is not None and len([t for t in rows if t["state"] in ("todo", "rejected")]) > 1
        sig = "|".join("%s:%s:%s:%s:%s" % (t["id"], t["state"], t.get("by") or "", t["name"], t.get("clue") or "") for t in rows) + self._one + str(self.calm)
        if sig != self._tiles_sig:
            key = state.focus_key()
            self._tiles_sig = sig
            b = r.get("bingo")
            if b:
                cells = set(i for line in b["lines"] for i in line)
                self.tiles_panel.role = ["play-grid", "play-bingo", "bingo-c%d" % b["cols"]]
                self.tiles_panel.items = [dict(t, _bingo=True, _line=i in cells) for i, t in enumerate(r["treasures"])]
                if 0 <= self._bingos < b["count"]:
                    window.PH.banner("BINGO!")
                self._bingos = b["count"]
            elif one is not None:
                self.tiles_panel.role = ["play-grid", "pn-one-grid"]
                self.tiles_panel.items = [dict(one, _one=True)]
            else:
                self.tiles_panel.role = ["play-grid"]
                self.tiles_panel.items = r["treasures"]
            if key:
                state.refocus(self.tiles_panel, key)

    def _relay(self, relay):
        """Whose turn it is, as two pictures and as a spoken sentence."""
        self.relay = relay
        self.relay_box.visible = bool(relay)
        if not relay:
            return
        said = []
        for who, badge, label, verb in (("read", self.read_badge, self.read_text, "reads the clue"), ("find", self.find_badge, self.find_text, "finds it")):
            m = next(x for x in relay["members"] if x["badge"] == relay[who])
            badge.topper, badge.colour = m["badge"], window.PH.badgeColour(m["band"])
            label.text = "%s %s" % (m["badge"].capitalize(), verb)
            said.append(label.text + ".")
            if who == "read":
                relay["reader_can"] = m["band"] != "little"
        self.relay_voice.text = " ".join(said)

    @handle("calm_button", "click")
    def calm_button_click(self, **event_args):
        self.my_calm = not self.my_calm
        ph.set_calm_here(self.my_calm)
        self._tiles_sig = ""
        self._draw(self.st)

    @handle("other_button", "click")
    def other_button_click(self, **event_args):
        todo = [t["id"] for t in self.st["treasures"] if t["state"] in ("todo", "rejected")]
        if todo:
            self._one = todo[(todo.index(self._one) + 1) % len(todo)] if self._one in todo else todo[0]
            self._tiles(self.st)

    @handle("quiet_button", "click")
    def quiet_button_click(self, **event_args):
        ph.stop_sound()
        self.quiet_box.visible = True
        state.focus(self.quiet_done)

    @handle("quiet_done", "click")
    def quiet_done_click(self, **event_args):
        self.quiet_box.visible = False
        state.focus(self.quiet_button)

    def _start_show(self, h):
        """3, 2, 1, Go! then the welcome message."""
        def after():
            if h.get("intro_key") or h.get("message"):
                ph.say_clue(h.get("intro_key"), h.get("message"))
        window.PH.countdown(3, anvil.js.report_exceptions(after))

    def _done(self, r, together):
        p = r["player"]
        me = next((t for t in r["team"] if t.get("me")), {})
        full = r["found"] >= r["total"] > 0
        if together:
            self.headline.text = "Team cake complete!" if full else "Your team lit %d candles!" % r["found"]
        elif full and me.get("rank") == 1:
            self.headline.text = "You lit every candle first!"
        elif full and r.get("bingo"):
            self.headline.text = "Full card! Every candle is lit!"
        elif full:
            self.headline.text = "You lit every candle!"
        else:
            self.headline.text = "Time's up! You lit %s!" % state.plural(r["found"], "candle")
        quiet = bool(r["hunt"].get("quiet") or self.calm)
        if quiet and not together:
            self.headline.text = "You lit every candle!" if full else "You lit %s!" % state.plural(r["found"], "candle")
        rank = None if quiet else me.get("rank")
        if not together and rank and len(r["team"]) > 1:
            self.subline.text = "You came %s out of %d. Now blow out the candles!" % (_ordinal(rank), len(r["team"]))
        else:
            self.subline.text = "Now blow out the candles and make a wish!"
        if self.cake.blown:  # the 3-second refresh must not ask again once they're out
            self.subline.text = self._hooray()
        elif self._blowing:
            self.subline.text = "Blow on the tablet, hard!"
        self.team_title.text = "Results" if not quiet else "Everybody who played"
        self.award.award = me.get("award")
        self.stickers_panel.items = [{"id": s, "size": 72} for s in (p.get("stickers") or [])]
        if not self.cake.blown and not self._blowing:
            self.blow_button.visible = r["found"] > 0
        corners = [k for k in ph.kid_corners() if k.get("name") == p["name"]] if p.get("kid") else []
        self.corner_link.visible = bool(corners)
        if corners:
            state.set_attr(self.corner_link, "href", router.href("kid", corners[0]["token"]))
        if not self._celebrated:
            self._celebrated = True
            ph.sfx("tada")
            ph.confetti()

    # ---- the kid opens a treasure
    def _open(self, treasure, **event_args):
        if self.phase != "hunt":
            return
        from ...Dialogs.Find import Find
        self._busy = True
        try:
            r = alert(Find(treasure=treasure, hunt=self.st["hunt"], token=self.token, total=self.st["total"], relay=self.relay),
                      large=True, buttons=[], role="app-dialog")
        finally:
            self._busy = False
        if r and r.get("ok"):
            self._draw(r)
        else:
            self._refresh()

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        r = state.call("go", self.token)
        if r:
            self.phase = "ready"
            self._draw(r)
            self.phase = r["phase"]
            self._start_show(r["hunt"])

    # ---- blowing out the candles
    @handle("blow_button", "click")
    def blow_button_click(self, **event_args):
        self._blowing = True
        self.blow_button.visible = False
        self.tap_button.visible = True
        self.level_box.visible = True
        self.subline.text = "Blow on the tablet, hard!"
        try:
            window.PH.blowStart(self._level, self._blown_cb)
        except Exception:
            self.level_box.visible = False
            self.subline.text = "Tap the button to blow them out!"

    def _on_level(self, level):
        self.dom_nodes["level"].style.transform = "scaleX(%.2f)" % max(0.03, float(level))

    @handle("tap_button", "click")
    def tap_button_click(self, **event_args):
        window.PH.blowStop()
        self._blown()

    def _hooray(self):
        name = self.st["hunt"].get("birthday_name") or ""
        return "Hooray! Happy birthday%s!" % ((" " + name) if name else "")

    def _blown(self):
        self._blowing = False
        self.cake.blown = True
        self.tap_button.visible = self.blow_button.visible = False
        self.level_box.visible = False
        self.subline.text = self._hooray()
        ph.sfx("whoosh")
        window.setTimeout(lambda: (ph.sfx("tada"), ph.confetti()), 500)

    # ---- sound on / off
    @handle("mute_button", "click")
    def mute_button_click(self, **event_args):
        ph.set_muted(not ph.muted())
        self._mute_draw()

    def _mute_draw(self):
        m = ph.muted()
        self.mute_button.text = "Sound off" if m else "Sound on"
        self.mute_button.role = ["btn", "btn-icon", "btn-sm", "ic-mute" if m else "ic-volume", "play-mute"]
        state.set_control_attr(self.mute_button, "aria-pressed", "true" if m else "false")
