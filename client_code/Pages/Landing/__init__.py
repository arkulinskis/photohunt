import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import LandingTemplate
from ... import lifetime, ph, router, state


# The app's video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "18FuAPP2Gq0"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "AnM0nRxSHQw"


class Landing(LandingTemplate):
    """#landing, the front page: a little 3D party room where five things hide (tap one: click, and a candle lights; five
    lit candles may be blown out), the photo promise, how it works, planner, themes, FAQ. The plain buttons under the room do
    the same as tapping in it, and still work when 3D doesn't. Static copy lives in the template; only the variations are set here:
    signed in or not, and the shortcuts this tablet remembers (Kids' corners, games in progress)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.found: list = []
        self._room = None
        self.blow_row.visible = False
        s = lifetime.status()
        if s.get("gate"):
            self.dom_nodes["free_text"].textContent += " The three theme packs with four extra photo book designs cost $%g once. There is no subscription." % (s.get("price") or 9)
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        if me:
            state.set_attr(self.band_link, "href", "#home")
        saved = [{"href": router.href("kid", k["token"]), "title": "%s's corner" % k["name"], "sub": "Kids' corner",
                  "topper": k.get("topper"), "colour": k.get("colour")} for k in ph.kid_corners()]
        saved += [{"href": router.href("play", g["token"]), "title": g.get("title") or ("Hunt " + c),
                   "sub": "Keep playing as %s" % g.get("name", ""), "topper": "star", "colour": "lemon"} for c, g in ph.games().items()]
        self.saved_panel.items = saved[:6]
        self.saved_box.visible = bool(saved)

    # ---- the room
    @handle("", "show")
    def form_show(self, **event_args):
        window.setTimeout(self._start_room, 30)

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self._room:
            self._room.dispose()
            self._room = None

    def _start_room(self):
        try:
            window.PH.load("nd")
            self._room = window.PH.party3d(self.dom_nodes["room"], anvil.js.report_exceptions(self._found))
        except Exception as e:   # the drawn cake and the buttons stay
            print("3D room not loaded: %r" % (e,))

    def _word(self, key):
        """The plain button of one hidden thing."""
        return anvil.js.get_dom_node(self.finds_row).querySelector('[data-key="%s"]' % key)

    def find_click(self, event):
        key = event.currentTarget.getAttribute("data-key")
        if self._room:
            self._room.find(key)
        self._found(key)

    def _found(self, key):
        key = str(key)
        if key in self.found:
            return
        self.found.append(key)
        n = len(self.found)
        b = self._word(key)
        b.classList.add("on")
        b.setAttribute("aria-label", b.textContent.strip() + ", found")
        self.hero_cake.lit = n
        ph.sfx("shutter")
        window.setTimeout(lambda: ph.sfx("ding"), 220)
        say = self.dom_nodes["say"]
        if n < 5:
            say.textContent = "Click! You found the %s. %s lit, %d to go." % (key, state.plural(n, "candle"), 5 - n)
            return
        say.textContent = "All five! Now make a wish."
        self.finds_row.visible, self.blow_row.visible = False, True
        self.blow_button.visible = True
        self.again_button.visible = False

    @handle("blow_button", "click")
    def blow_button_click(self, **event_args):
        if self._room:
            self._room.blow()
        self.hero_cake.blown = True
        ph.sfx("whoosh")
        window.setTimeout(lambda: (ph.sfx("tada"), ph.confetti()), 450)
        self.dom_nodes["say"].textContent = "That was a hunt. At a real party, the pictures are of your own things."
        self.blow_button.visible, self.again_button.visible = False, True
        state.focus(self.again_button)

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        self.found = []
        self.hero_cake.blown, self.hero_cake.lit = False, 0
        if self._room:
            self._room.again()
        for k in ("teddy", "sock", "teapot", "ball", "duck"):
            self._word(k).classList.remove("on")
            self._word(k).removeAttribute("aria-label")
        self.finds_row.visible, self.blow_row.visible = True, False
        self.dom_nodes["say"].textContent = "They are hiding again. Tap the first one you see!"

    def _play(self, event):
        """Swap the video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_VIDEO + '?autoplay=1&rel=0&playsinline=1" '
            'title="PhotoHunt video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')


    def _play_howto(self, event):
        """Swap the how-to video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame_howto"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_HOWTO + '?autoplay=1&rel=0&playsinline=1" '
            'title="PhotoHunt how-to video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')