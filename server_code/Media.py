"""Photos and voice clips: checking uploads, and serving them by random key.

Photos (treasure pictures the grown-up took, finds the kids snapped) and voice clips (clues, the welcome message)
are stored as Media on their rows, each with its own random key. A photo's key alone opens nothing: link(key) adds an end
time and a signature only this server can make, and only calls that checked who is asking (the hunt's owner, or a player of
that hunt) hand one out. A link works for one to two hours, so an address that leaks soon opens nothing. A child's photo
is never written to the browser's disk cache (no-store) and stops at its own date (Photos.py).
Voice clips (the grown-up's recordings) keep their plain random key: /_/api/voice/<key>.
Voice clips are served with byte ranges (Safari and iPhones won't play audio without them).
"""
import hashlib
import hmac
import re
import secrets

import anvil
import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import common as C

MAX_PHOTO = 3 * 1024 * 1024    # the browser shrinks photos to ~1024 px JPEG (~150 KB) before sending
MAX_AUDIO = 3 * 1024 * 1024    # a clue is a few seconds; 3 MB is minutes
MAX_SECONDS = 90
KEY_RE = re.compile(r"^[A-Za-z0-9_-]{20,40}$")
PHOTO_TYPES = ("image/jpeg", "image/png", "image/webp")


def new_key():
    return secrets.token_urlsafe(18)


LINK_SECONDS = 3600
_secret: dict = {}


@tables.in_transaction
def _make_secret():
    if C.get_setting("photo_link_secret") is None:
        C.set_setting("photo_link_secret", secrets.token_urlsafe(32))
    return C.get_setting("photo_link_secret")


def _sign(key, end):
    if "v" not in _secret:
        _secret["v"] = C.get_setting("photo_link_secret") or _make_secret()
    return hmac.new(str(_secret["v"]).encode(), ("%s.%d" % (key, end)).encode(), hashlib.sha256).hexdigest()[:32]


def link(key):
    """The address part of a photo, for somebody the caller has already checked. The same for a whole hour, so a page that
    refreshes every few seconds doesn't load its pictures again."""
    if not key:
        return None
    end = int(C.now().timestamp() // LINK_SECONDS + 2) * LINK_SECONDS
    return "%s.%d.%s" % (key, end, _sign(key, end))


def _open_link(text):
    """The photo key of a link that is genuine and still open, else None."""
    parts = str(text or "").split(".")
    if len(parts) != 3 or not KEY_RE.match(parts[0]) or not re.match(r"^\d{9,11}$", parts[1]):
        return None
    key, end = parts[0], int(parts[1])
    if end < C.now().timestamp() or not hmac.compare_digest(parts[2], _sign(key, end)):
        return None
    return key


def photo(media):
    """(BlobMedia, None) for an acceptable photo, or (None, message)."""
    if not isinstance(media, anvil.Media):
        return None, "The picture didn't arrive. Please try again."
    ctype = (media.content_type or "").split(";")[0].strip().lower()
    if ctype not in PHOTO_TYPES:
        return None, "That file isn't a photo."
    size = media.length or 0
    if size < 100:
        return None, "The picture was empty. Please try again."
    if size > MAX_PHOTO:
        return None, "That picture is too big. Please try a smaller one."
    return anvil.BlobMedia(ctype, media.get_bytes(), name="photo.jpg"), None


def audio(media, seconds):
    """(BlobMedia, seconds, None) for an acceptable recording, or (None, 0, message)."""
    if not isinstance(media, anvil.Media):
        return None, 0, "The recording didn't arrive. Please try again."
    ctype = (media.content_type or "").split(";")[0].strip().lower()
    if not ctype.startswith("audio/") and ctype != "video/webm":  # some browsers label sound-only WebM as video
        return None, 0, "That isn't a sound recording."
    if ctype == "video/webm":
        ctype = "audio/webm"
    size = media.length or 0
    if size < 200:
        return None, 0, "The recording was empty. Check the microphone and try again."
    if size > MAX_AUDIO:
        return None, 0, "That recording is too long. Keep clues under a minute."
    try:
        secs = float(seconds)
    except (TypeError, ValueError):
        secs = 0.0
    secs = max(0.0, min(float(MAX_SECONDS), secs))
    return anvil.BlobMedia(ctype, media.get_bytes(), name="voice"), round(secs, 1), None


def _range(raw, header):
    """(status, body bytes, extra headers) honouring a single "Range: bytes=a-b" request."""
    m = re.match(r"^bytes=(\d*)-(\d*)$", (header or "").strip())
    n = len(raw)
    if not m or (not m.group(1) and not m.group(2)):
        return 200, raw, {}
    if m.group(1):
        a = int(m.group(1))
        b = min(int(m.group(2)), n - 1) if m.group(2) else n - 1
    else:
        a, b = max(0, n - int(m.group(2))), n - 1
    if a >= n or a > b:
        return 416, b"", {"Content-Range": "bytes */%d" % n}
    return 206, raw[a:b + 1], {"Content-Range": "bytes %d-%d/%d" % (a, b, n)}


def _serve(media, key, ranges=False, store=True):
    etag = '"%s"' % key
    ctype = media.content_type or "application/octet-stream"
    headers = {"Content-Type": ctype, "Cache-Control": "private, no-cache" if store else "private, no-store", "ETag": etag,
               "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"}
    if ranges:
        headers["Accept-Ranges"] = "bytes"
    req = getattr(anvil.server, "request", None)
    req_headers = (getattr(req, "headers", None) or {}) if req is not None else {}
    if req_headers.get("if-none-match") == etag:
        return anvil.server.HttpResponse(304, "", headers=headers)
    raw = media.get_bytes()
    status, body, extra = (200, raw, {})
    if ranges and req_headers.get("range"):
        status, body, extra = _range(raw, req_headers.get("range"))
    headers.update(extra)
    return anvil.server.HttpResponse(status, anvil.BlobMedia(ctype, body), headers=headers)


def _missing():
    return anvil.server.HttpResponse(404, "Not found", headers={"Content-Type": "text/plain"})


@anvil.server.http_endpoint("/photo/:key")
def photo_file(key, **kw):
    key = _open_link(key)
    if key is None:
        return _missing()
    row = app_tables.treasures.get(photo_key=key)
    if row is not None:
        return _serve(row["photo"], key) if row["photo"] is not None else _missing()
    f = app_tables.finds.get(photo_key=key)
    if f is None or f["photo"] is None:
        return _missing()
    if f["delete_after"] is not None and f["delete_after"] <= C.now():
        f.update(photo=None, photo_key=None, delete_after=None)
        return _missing()
    return _serve(f["photo"], key, store=False)


@anvil.server.http_endpoint("/voice/:key")
def voice_file(key, **kw):
    key = str(key or "")
    if not KEY_RE.match(key):
        return _missing()
    row = app_tables.treasures.get(voice_key=key)
    media = row["voice"] if row is not None else None
    if media is None:
        hunt = app_tables.hunts.get(intro_key=key)
        media = hunt["intro_audio"] if hunt is not None else None
    if media is None:
        return _missing()
    return _serve(media, key, ranges=True)
