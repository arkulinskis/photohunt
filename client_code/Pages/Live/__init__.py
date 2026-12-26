import json

import anvil.js
import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import LiveTemplate
from ... import kidview, ph, router, state

STATUS = {"draft": ("Waiting to start", "badge-warn"), "live": ("Hunt on!", "badge-good"), "finished": ("Finished", "badge")}


class Live(LiveTemplate):
    """#live/<id>, the grown-up's live board: a big cake with the party's real candles, the clock, the pace of the party
    (pause, slower, faster, cake time, surprise, rain), what the children see right now, photos to check, players, the join
    QR and what's happening. Asks the server again every 3 seconds and redraws a list only when it changed."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.hid = args[0] if args else ""
        self.h: dict = {}
        self._poll = 0
        self._shown = False
        self._tick = 0
        self._left = -1
        self._last_review = 0
        self._sig: dict = {}
        self._cake = None
        self._keys = anvil.js.report_exceptions(self._key)
        self.big_side.visible = False
        state.heading(self.title, 1)
        self.review_panel.add_event_handler("x-review", self._review)
        self.players_panel.add_event_handler("x-remove", self._remove)
        r: dict = {"ok": False}
        if self.hid:
            r = anvil.server.call("live_board", self.hid)
        self.gone.visible = not r.get("ok")
        self.main.visible = bool(r.get("ok"))
        if r.get("ok"):
            self._draw(r)

    @handle("", "show")
    def form_show(self, **event_args):
        self._shown = True
        if self.h and not self._poll:
            self._poll = window.setInterval(self._refresh, 3000)
            self._tick = window.setInterval(self._count, 1000)
            window.document.addEventListener("keydown", self._keys)
            window.setTimeout(self._start_cake, 50)

    @handle("", "hide")
    def form_hide(self, **event_args):
        self._shown = False
        if self._poll:
            window.clearInterval(self._poll)
            window.clearInterval(self._tick)
            window.document.removeEventListener("keydown", self._keys)
            self._poll = self._tick = 0
        if self._cake:
            self._cake.dispose()
            self._cake = None

    def _start_cake(self):
        """The 3D cake comes last: the drawn cake is there from the start and stays if this fails."""
        try:
            window.PH.load("nd")
            if self._shown:
                self._cake = window.PH.cake3d(self.dom_nodes["cake3d"], self._cake_now)
        except Exception as e:
            print("3D cake not loaded: %r" % (e,))

    def _refresh(self):
        if not self._shown:
            return
        try:
            r = anvil.server.call_s("live_board", self.hid)
        except Exception:
            return
        if r.get("ok"):
            self._draw(r)

    def _count(self):
        if self._left > 0 and self.h.get("status") == "live" and not self.h.get("paused"):
            self._left -= 1
            self.clock.text = self.big_clock.text = ph.clock(self._left)
            if self._left == 0:
                self._refresh()

    def _changed(self, key, value):
        """True when this part of the board is different from the last draw."""
        s = json.dumps(value, default=str)
        if self._sig.get(key) == s:
            return False
        self._sig[key] = s
        return True

    def _draw(self, r):
        h = self.h = r["hunt"]
        self.title.text = h["title"]
        draft, live, done = h["status"] == "draft", h["status"] == "live", h["status"] == "finished"
        paused, quiet = live and h["paused"], r["quiet"]
        label, role = ("Paused", "badge-warn") if paused else STATUS.get(h["status"], STATUS["draft"])
        self.status.text, self.status.role = label, ["badge", role]
        ps, total = r["players"], r["total"]
        self.players_count.text = state.plural(len(ps), "team" if h["teams"] else "player")
        together_clock = h["start_mode"] == "together"
        self._clock(r, h, draft, live, done, paused, together_clock)
        self._buttons(r, h, draft, live, done, paused, together_clock, ps)
        self._kid_words(r, h, draft, live, done, paused, together_clock)

        together, found = h["win_style"] == "together", r["found"]
        self._cake_now = {"flavour": h["flavour"], "total": total, "lit": found, "blown": False}
        self.flat_cake.flavour, self.flat_cake.total, self.flat_cake.lit = h["flavour"], total, found
        self.dom_nodes["count"].textContent = "%d of %d" % (found, total)
        self.dom_nodes["count_sub"].textContent = "candles are lit" if (together or len(ps) < 2) else "found by somebody"
        if self._cake and self._changed("cake", self._cake_now):
            self._cake.set(self._cake_now)

        for link, page in ((self.back_link, "hunt"), (self.album_link, "album"), (self.show_link, "show")):
            state.set_attr(link, "href", router.href(page, h["id"]))
        self.show_link.visible = done and bool(ps)
        key = state.focus_key()
        if self._changed("players", [ps, h["status"]]):
            self.players_panel.items = [dict(p, _mine=True, _together=together, _quiet=quiet, total=total, _status=h["status"]) for p in ps]
        self.no_players.visible = not ps
        if self._changed("review", [x["id"] for x in r["review"]]):
            self.review_panel.items = r["review"]
        self.review_count.text = str(len(r["review"]))
        self.review_count.visible = bool(r["review"])
        self.no_review.visible = not r["review"]
        if len(r["review"]) > self._last_review:
            ph.sfx("pop")
        self._last_review = len(r["review"])
        if self._changed("feed", [[x["id"], x["status"]] for x in r["feed"]]):
            self.feed_panel.items = r["feed"]
        self.no_feed.visible = not r["feed"]
        if self.qr.text != ph.join_url(h["code"]):
            self.qr.text = self.big_qr.text = ph.join_url(h["code"])
        self.code.text = self.big_code.text = h["code"]
        self.big_title.text = h["title"]
        if key:
            state.refocus(self.main, key)

    def _clock(self, r, h, draft, live, done, paused, together_clock):
        left = r.get("seconds_left")
        self._left = left if left is not None else -1
        if done:
            words = "Done", "The hunt is over"
        elif paused:
            words = (ph.clock(left) if left is not None else "Pause"), "the clock stands still"
        elif left is not None:
            words = ph.clock(left), "until the candles"
        elif draft and together_clock and h["time_limit"] and not r["quiet"]:
            words = ph.clock(h["time_limit"] * 60), "starts when you press Start"
        elif live and not together_clock and h["time_limit"] and not r["quiet"]:
            words = "Go!", "each child has their own clock"
        else:
            words = ("Go!" if live else "Ready"), "no time limit"
        self.clock.text, self.clock_sub.text = words
        self.big_clock.text = words[0]

    def _buttons(self, r, h, draft, live, done, paused, together_clock, ps):
        self.start_button.visible = draft and together_clock
        self.reset_button.visible = done
        self.pace_box.visible = live or (draft and bool(r["outdoor"]))
        timed = r.get("seconds_left") is not None or (not together_clock and h["time_limit"] and not h["calm"])
        self.pause_button.visible = self.cake_button.visible = self.end_button.visible = live
        self.pause_button.text = "Go on" if paused else "Pause"
        self.pause_button.role = ["btn", "btn-primary", "ic-play" if paused else "ic-pause"]
        self.slower_button.visible = live and bool(timed)
        self.faster_button.visible = live and bool(timed)
        self.surprise_button.visible = live and h["kind"] != "bingo"
        self.rain_button.visible = bool(r["outdoor"]) and not done
        self.rain_button.text = "Sun is back" if h["rain"] else "It rains"
        self.rain_note.text = ("Rain plan is on: every task works indoors, finds and candles stayed." if h["rain"]
                               else "It rains swaps %s for indoor ones. Finds and candles stay." % state.plural(r["outdoor"], "outdoor task")) if self.rain_button.visible else ""
        self.rain_note.visible = bool(self.rain_note.text)
        if draft and together_clock:
            self.hint.text = "Children who scan the code wait in the lobby. Press Start when everyone is ready."
        elif draft:
            self.hint.text = "Each child starts when they press Go on their tablet."
        elif done:
            self.hint.text = "Everyone gets an award! Put the Party show on the TV, or open the album for photos and certificates."
        else:
            self.hint.text = ""
        self.hint.visible = bool(self.hint.text)

    def _kid_words(self, r, h, draft, live, done, paused, together_clock):
        phase = "done" if done else "pause" if paused else "hunt" if live else ("lobby" if together_clock else "ready")
        head, sub = kidview.words(phase, dict(h, quiet=r["quiet"]), r["total"])
        self.dom_nodes["sees_head"].textContent, self.dom_nodes["sees_sub"].textContent = head, sub
        more = []
        if live and not paused:
            more.append("The clock on their screen: %s." % ("counting down" if (r.get("seconds_left") is not None or (not together_clock and h["time_limit"])) and not h["calm"] else "none"))
        if h["rain"]:
            more.append("Indoor tasks because of the rain.")
        if r["surprises"]:
            more.append("Surprise: %s" % r["surprises"][-1]["text"])
        self.dom_nodes["sees_more"].textContent = " ".join(more)

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        r = state.call("start_hunt", self.hid)
        if r:
            ph.sfx("go")
            state.toast("The hunt is on!", "ok")
            self._refresh()

    # ---- pace of the party
    def _pace(self, action, value, said):
        if state.call("set_pace", self.hid, action, value):
            state.toast(said, "ok")
            self._refresh()

    @handle("pause_button", "click")
    def pause_button_click(self, **event_args):
        if self.h.get("paused"):
            self._pace("resume", 0, "On we go. Nobody lost any time.")
        else:
            self._pace("pause", 0, "Paused on every tablet")

    @handle("slower_button", "click")
    def slower_button_click(self, **event_args):
        self._pace("slower", 5, "5 more minutes")

    @handle("faster_button", "click")
    def faster_button_click(self, **event_args):
        self._pace("faster", 5, "5 minutes less. Everybody has at least one more minute.")

    @handle("cake_button", "click")
    def cake_button_click(self, **event_args):
        self._pace("cake", 5, "The hunt ends in 5 minutes. Time to find the matches.")

    @handle("surprise_button", "click")
    def surprise_button_click(self, **event_args):
        from ...Dialogs.Surprise import Surprise
        if alert(Surprise(hunt_id=self.hid), large=True, buttons=[], role="app-dialog"):
            state.toast("Surprise sent", "ok")
            self._refresh()

    @handle("rain_button", "click")
    def rain_button_click(self, **event_args):
        on = not self.h.get("rain")
        r = state.call("rain_plan", self.hid, on)
        if r:
            state.toast("%s swapped. Finds and candles stay." % state.plural(r["swapped"], "task") if on else "The outdoor tasks are back", "ok")
            self._refresh()

    @handle("end_button", "click")
    def end_button_click(self, **event_args):
        if confirm("Everyone's results are final and the kids see their cakes.", title="End the hunt now?",
                   buttons=[("Keep going", False), ("End the hunt", True)]):
            if state.call("end_hunt", self.hid):
                ph.sfx("tada")
                self._refresh()

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        if confirm("Players and their finds are cleared, the treasures stay. Kids scan the same code again.",
                   title="Play again?", buttons=[("Cancel", False), ("Play again", True)]):
            if state.call("reset_hunt", self.hid):
                self._refresh()

    # ---- big screen: the cake, the count and the code, readable from across the room
    def _big(self, on):
        self.stage.classes.update({"pn-big": on})
        self.big_side.visible = on
        state.focus(self.big_close if on else self.big_button)

    @handle("big_button", "click")
    def big_button_click(self, **event_args):
        self._big(True)

    @handle("big_close", "click")
    def big_close_click(self, **event_args):
        self._big(False)

    def _key(self, event):
        if getattr(event, "key", None) == "Escape" and self.big_side.visible:
            self._big(False)

    def _review(self, find, approve, **event_args):
        if state.call("review_find", find["id"], approve) is not None:
            if approve:
                ph.sfx("ding")
            self._refresh()

    def _remove(self, player, **event_args):
        if confirm("Their finds are removed too.", title="Remove %s?" % player["name"],
                   buttons=[("Cancel", False), ("Remove", True)]):
            if state.call("remove_player", player["id"]) is not None:
                self._refresh()
