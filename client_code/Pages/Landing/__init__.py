from anvil import *

from ._anvil_designer import LandingTemplate
from ... import ph, router, state


# The app's video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "18FuAPP2Gq0"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "AnM0nRxSHQw"


class Landing(LandingTemplate):
    """#landing, the front page: the promise (polaroids drop in around the cake and light its candles), how it works,
    the three kinds of hunt, features, FAQ. Static copy lives in the template; only the variations are set here:
    signed in or not, and the shortcuts this tablet remembers (Kids' corners, games in progress)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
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